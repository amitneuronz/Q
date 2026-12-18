#!/usr/bin/env python3
"""Read-only checks for Q development and the optional Unreal toolchain."""

import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import stat
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def run(*args, env=None):
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=30, env=env)
        return result.returncode == 0, (result.stdout or result.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, type(error).__name__


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-unreal', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    settings = {}
    env_file = ROOT / '.env'
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            key, separator, value = line.partition('=')
            if separator and key.strip().startswith('CINE_'):
                tokens = shlex.split(value, comments=True)
                settings[key.strip()] = ' '.join(tokens)
    settings.update({key: value for key, value in os.environ.items() if key.startswith('CINE_')})
    checks = []

    def check(name, passed, detail, required=True):
        checks.append(dict(name=name, passed=bool(passed), detail=detail, required=required))

    check('Python', sys.version_info >= (3, 12), platform.python_version())
    check('Native architecture', platform.machine() == 'arm64', platform.machine())
    check('Project virtual environment', Path(sys.prefix).resolve() == (ROOT / '.venv').resolve(), sys.prefix)
    for package in ['Q', 'fastapi', 'pydantic', 'uvicorn', 'pytest', 'jsonschema']:
        try:
            version = importlib.metadata.version(package)
            check(package, True, version)
        except importlib.metadata.PackageNotFoundError:
            check(package, False, 'not installed')
    for tool in ['git', 'node', 'ffmpeg', 'ffprobe']:
        configured = {'ffmpeg': 'CINE_FFMPEG', 'ffprobe': 'CINE_FFPROBE'}.get(tool)
        executable = settings.get(configured, '') if configured else ''
        executable = executable or shutil.which(tool)
        ok, output = run(executable, '-version' if tool in ['ffmpeg', 'ffprobe'] else '--version') if executable else (False, 'not found')
        check(tool, ok, str(executable or 'not found'))
        if tool == 'ffmpeg' and ok:
            ok, filters = run(executable, '-hide_banner', '-filters')
            check('Subtitle filters', ok and any('subtitles' in line for line in filters.splitlines()), 'libass subtitles filter required')
    ok, output = run('git', 'lfs', 'version')
    check('Git LFS', ok, output.splitlines()[0] if output else 'not found')
    check('Local configuration', env_file.is_file() and stat.S_IMODE(env_file.stat().st_mode) == 0o600, '.env present with mode 0600')
    data = Path(settings.get('CINE_DATA_DIR') or Path.home() / 'Library/Application Support/CineEngine3')
    token = Path(settings.get('CINE_TOKEN_FILE') or data / 'api-bearer-token')
    check('Runtime root', data.is_dir() and stat.S_IMODE(data.stat().st_mode) == 0o700, str(data))
    token_ok = token.is_file() and not token.is_symlink() and token.stat().st_uid == os.getuid() and stat.S_IMODE(token.stat().st_mode) == 0o600 and token.stat().st_size > 0
    check('Token file', token_ok, 'owned, nonempty, regular 0600 file; contents never displayed')
    for folder in ['db', 'catalog', 'jobs', 'audio', 'face_bakes', 'artifacts', 'logs']:
        check(f'Runtime {folder}', (data / folder).is_dir(), str(data / folder))
    disk_path = data if data.is_dir() else ROOT
    check('Disk planning baseline', shutil.disk_usage(disk_path).free >= 200 * 1024**3, '200 GiB available', required=False)
    env = os.environ.copy()
    if not env.get('DEVELOPER_DIR') and Path('/Applications/Xcode.app/Contents/Developer').is_dir():
        env['DEVELOPER_DIR'] = '/Applications/Xcode.app/Contents/Developer'
    ok, output = run('xcodebuild', '-version', env=env)
    check('Full Xcode', ok, output.splitlines()[0] if ok else 'not installed/selected or first launch incomplete', required=args.require_unreal)
    host_version = platform.mac_ver()[0]
    host_major = int(host_version.split('.')[0]) if host_version else 0
    xcode_match = re.search(r'^Xcode (\d+)(?:\.[\d]+)*', output) if ok else None
    xcode_major = int(xcode_match.group(1)) if xcode_match else 0
    candidate_ok = xcode_major == 27 if host_major == 27 else ok and output.splitlines()[0] == 'Xcode 26.1.1'
    candidate_detail = ('macOS 27 requires Xcode 27.x; Unreal compatibility remains unverified'
                        if host_major == 27 else '26.1.1 candidate for older supported macOS; verify Apple host requirements and Unreal compatibility')
    check('Xcode candidate version', candidate_ok, candidate_detail, required=args.require_unreal)
    sdk_ok, sdk_output = run('xcrun', '--sdk', 'macosx', '--show-sdk-path', env=env)
    check('macOS SDK', sdk_ok, sdk_output if sdk_ok else 'SDK unavailable', required=args.require_unreal)
    metal_ok, metal_output = run('xcrun', '--sdk', 'macosx', 'metal', '--version', env=env)
    check('Metal compiler', metal_ok, metal_output.splitlines()[0] if metal_ok else 'missing Metal Toolchain; install with xcodebuild -downloadComponent MetalToolchain', required=args.require_unreal)
    launcher_candidates = [Path('/Applications/Epic Games Launcher.app'), Path.home() / 'Applications/Epic Games Launcher.app']
    launcher = next((path for path in launcher_candidates if path.is_dir()), None)
    check('Epic Games Launcher', launcher is not None, str(launcher) if launcher else 'not found in system or user Applications', required=False)
    for key, label in [('CINE_UNREAL_EDITOR', 'Unreal Editor'), ('CINE_UNREAL_PROJECT', 'Unreal project')]:
        value = settings.get(key, '')
        path = Path(value) if value else None
        valid = path is not None and path.is_file()
        if key == 'CINE_UNREAL_EDITOR' and valid:
            valid = os.access(path, os.X_OK)
        check(label, valid, value or 'not configured', required=args.require_unreal)
    passed = all(item['passed'] for item in checks if item['required'])
    rendering_checks = {'Full Xcode', 'Xcode candidate version', 'macOS SDK', 'Metal compiler', 'Unreal Editor', 'Unreal project'}
    development_ready = all(item['passed'] for item in checks if item['required'] and item['name'] not in rendering_checks)
    unreal_ready = development_ready and all(item['passed'] for item in checks if item['name'] in rendering_checks)
    report = dict(development_ready=development_ready, unreal_toolchain_ready=unreal_ready, unreal_compatibility_verified=False, macos_version=host_version, required_checks_passed=passed, mode='unreal-toolchain' if args.require_unreal else 'development', checks=checks, runtime_implemented=False)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for item in checks:
            status = 'OK' if item['passed'] else ('FAIL' if item['required'] else 'PENDING')
            print(f"[{status}] {item['name']}: {item['detail']}")
        print('Application runtime is still a scaffold; these checks do not verify rendering.')
    return 0 if passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
