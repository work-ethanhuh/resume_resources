# resume_resources

공개용 이력서 데이터와 포트폴리오, 개발 산출물을 관리하는 독립 리소스 저장소다. 특정 애플리케이션 프레임워크에 종속되지 않는다.

## 디렉터리 구조

```text
resume_resources/
├── README.md
├── .github/workflows/deploy.yml
├── scripts/prepare_resources.py
├── images/
│   └── kakao-qr.png
├── documents/
│   └── portfolio/
└── data/
    ├── profile.json
    ├── careers.json
    ├── education.json
    ├── contacts.json
    └── downloads.json
```

| 파일 | 관리 대상 |
| --- | --- |
| profile.json | 프로필, 전문 분야, 기술 그룹 |
| careers.json | 회사별 경력, 프로젝트, 업무, 수상 내역 |
| education.json | 학력 |
| contacts.json | 연락처 및 외부 링크 |
| downloads.json | 자료실 분류 및 자료 메타데이터 |

이미지는 `images/`, 다운로드 자료는 `documents/<분류 ID>/`에 저장한다. 파일명은 영문 소문자와 하이픈을 권장한다. `kakaoTalk.qrCodePath` 및 다운로드 `path`는 저장소 루트 기준 상대 경로를 사용한다.

## 초기 데이터 변환 정책

- 기존 `nextjs_resume/src/data/`의 TypeScript 상수 5개를 JSON으로 변환한다.
- 데이터 내용, 필드명, 객체 필드 순서 및 배열 순서를 유지한다.
- import, export, 타입 선언 등 TypeScript 문법만 제거하고 유효한 JSON 문법을 적용한다.
- 생략된 선택적 필드는 추가하지 않으며 빈 문자열과 빈 배열을 유지한다.
- UTF-8 인코딩(BOM 없음), 공백 2칸 들여쓰기를 사용한다.
- 기존 Next.js 프로젝트의 소스는 변경하지 않는다.

## 데이터 관리 정책

- 외부 데이터 연동 완료 후 이 저장소의 JSON을 데이터 원본(Source of Truth)으로 관리한다.
- 데이터별 JSON 파일을 독립적으로 관리하며 기존 ID와 타입 호환성을 유지한다.
- 필드 또는 스키마 변경 시 소비 프로젝트와의 호환성을 확인한다.
- 변경 후 JSON 문법과 데이터 구조를 검증한다.
- 자료실의 미등록 파일은 기존 `size` 값 `"-"` 및 `path` 생략 상태를 유지한다.

## 공개 정책

- 공개 가능한 이력서 데이터 및 첨부파일만 등록한다.
- 인증 정보, 비밀 키, 내부 서버 설정 및 비공개 문서는 등록하지 않는다.
- 공개 저장소의 원본 파일과 Git 변경 이력도 외부에서 열람할 수 있음을 고려한다.

## 배포 정책

GitHub Actions로 Primary 배포 후 Fallback 동기화를 요청한다. Next.js 조회 연동은 후속 작업이다.

- Primary: GitHub Pages.
- Fallback: 서브 Ubuntu의 독립 데이터 저장소.
- 자동 배포: `main` 브랜치 Push를 기준으로 GitHub Actions 실행.
- 주기적 동기화(Cron, Timer)는 사용하지 않는다.
- Fallback 배포 실패 시 마지막 정상 데이터를 유지하도록 구성한다.
- Next.js는 Primary를 우선 조회하고 실패 시 Fallback을 사용하도록 연동한다.
- 데이터 변경만으로 Next.js 재빌드 또는 컨테이너 재시작이 필요하지 않도록 설계한다.

### Fallback 동기화

- 자동 및 수동 배포 모두 main에서만 실행한다. 가공된 공개 리소스를 한 번 더 ZIP으로 묶어 현재 배포에만 `sync/resources-<sha256>.zip`으로 게시한다. 압축 파일도 공개되므로 숨김 파일을 포함해 비공개 자료를 두지 않는다.
- Pages 배포 성공 후 `RESUME_DISPATCH_TOKEN`으로 대상 저장소의 동기화 워크플로를 호출한다. 입력은 원본 커밋 SHA와 ZIP의 SHA-256이다. 호출 성공과 동기화 완료는 별도로 확인한다.
- 수신 측은 공개 ZIP 다운로드 및 해시 검증 실패 시 15초 간격으로 최대 5회 재시도한다. 교체 직전 main 최신 커밋과 다르거나 검증에 실패하면 기존 데이터를 유지한다.

## 배포용 리소스 가공

- main Push 또는 수동 Actions 실행 시 Python 표준 라이브러리 스크립트를 실행한다.
- JSON 5개 문법 및 최상위 타입, QR 경로, 등록된 첨부파일 존재 여부를 검증한다. 전체 필드 스키마 검증은 후속 작업이다.
- 원본 downloads.json의 size는 "-"로 관리한다. 배포본에서만 실제 파일 크기를 계산한다. 1024 기준 B, KB, MB, GB를 사용하며 B 이외는 소수점 두 자리로 표시한다.
- path가 없으면 size는 "-"로 유지하고, 등록된 경로에 파일이 없으면 배포를 중단한다.
- data/와 images/, documents/의 가공 결과 및 위 동기화용 ZIP을 배포한다.
- 원본 JSON을 수정하거나 자동 커밋하지 않는다.
- GitHub Pages Settings에서 Source를 GitHub Actions로 설정한다.
- 로컬 실행은 선택 사항이다: `python scripts/prepare_resources.py --output <새 출력 디렉터리>`. 출력은 저장소 외부를 권장한다.
- DPS, Docker, 추가 Python 패키지는 사용하지 않는다.
