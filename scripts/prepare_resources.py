"""Validate source resources and prepare a separate Pages artifact."""
import argparse
import json
import shutil
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
FILES = {'profile.json': dict, 'careers.json': list, 'education.json': list,
         'contacts.json': dict, 'downloads.json': list}


def resource(path, directory):
    if not isinstance(path, str) or '\\' in path or ':' in path:
        raise ValueError(f'Invalid resource path: {path!r}')
    rel = PurePosixPath(path)
    if rel.is_absolute() or '..' in rel.parts or not rel.parts or rel.parts[0] != directory:
        raise ValueError(f'Invalid resource path: {path!r}')
    target = ROOT.joinpath(*rel.parts).resolve()
    if not target.is_relative_to(ROOT / directory) or not target.is_file():
        raise ValueError(f'Missing or invalid resource: {path}')
    return target


def format_size(size):
    value = float(size)
    for unit in ('B', 'KB', 'MB', 'GB'):
        if value < 1024 or unit == 'GB':
            return f'{size} B' if unit == 'B' else f'{value:.2f} {unit}'
        value /= 1024


def reject_constant(value):
    raise ValueError(f'Invalid JSON constant: {value}')


def prepare(output):
    output = output.resolve()
    if output.exists() or output == ROOT or output in ROOT.parents:
        raise ValueError('Output must be a new directory.')
    if any(output.is_relative_to(ROOT / name) for name in ('data', 'images', 'documents', '.git')):
        raise ValueError('Output cannot be inside source resources.')
    data = {}
    for name, expected in FILES.items():
        value = json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'), parse_constant=reject_constant)
        if not isinstance(value, expected):
            raise ValueError(f'Unexpected root type: {name}')
        data[name] = value
    kakao = data['contacts.json']['kakaoTalk']
    resource(kakao['qrCodePath'], 'images')
    for category in data['downloads.json']:
        for item in category['items']:
            if 'path' not in item:
                item['size'] = '-'
            else:
                item['size'] = format_size(resource(item['path'], 'documents').stat().st_size)
    # Reject symlinks before copying public assets.
    for name in ('images', 'documents'):
        folder = ROOT / name
        if folder.is_symlink() or any(p.is_symlink() for p in folder.rglob('*')):
            raise ValueError(f'Symlinks are not allowed: {name}')
    output.mkdir(parents=True)
    try:
        (output / 'data').mkdir()
        for name, value in data.items():
            (output / 'data' / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        for name in ('images', 'documents'):
            if (ROOT / name).is_dir():
                shutil.copytree(ROOT / name, output / name)
    except Exception:
        shutil.rmtree(output)
        raise
    print(f'[OK] Prepared resources: {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        prepare(args.output)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'[FAIL] {exc}\n')
