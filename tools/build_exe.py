"""Build CrispUI.exe and pack it: python tools/build_exe.py [version]  ->  dist/CrispUI-<version>.zip (+ .sha256)

The exe is a folder build (--onedir), not --onefile: a single exe that unpacks itself into %TEMP% and has no
version info gets flagged by Defender's heuristics (Trojan:Win32/Wacatac.B!ml).
"""
import hashlib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIST = os.path.join(ROOT, 'dist')
WORK = os.path.join(ROOT, 'build_out', 'pyi')

VERSION_INFO = """VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}, mask=0x3f, flags=0x0, OS=0x40004,
                    fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'Crisp UI (open source)'),
      StringStruct('FileDescription', 'Crisp UI for Hearts of Iron IV'),
      StringStruct('FileVersion', '{ver}'),
      StringStruct('InternalName', 'CrispUI'),
      StringStruct('LegalCopyright', 'MIT License'),
      StringStruct('OriginalFilename', 'CrispUI.exe'),
      StringStruct('ProductName', 'Crisp UI'),
      StringStruct('ProductVersion', '{ver}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def main():
    ver = (sys.argv[1] if len(sys.argv) > 1 else '0.0').lstrip('v')
    if not re.fullmatch(r'\d+(\.\d+){0,3}', ver):
        sys.exit(f'bad version {ver!r}, expected something like 1.1')
    nums = tuple((list(map(int, ver.split('.'))) + [0, 0, 0])[:4])
    os.makedirs(WORK, exist_ok=True)
    info = os.path.join(WORK, 'version_info.txt')
    with open(info, 'w', encoding='utf-8') as f:
        f.write(VERSION_INFO.format(nums=nums, ver=ver))

    subprocess.run([
        sys.executable, '-m', 'PyInstaller', '--clean', '--noconfirm', '--onedir', '--windowed', '--noupx',
        '--name', 'CrispUI', '--icon', os.path.join(HERE, 'icon.ico'), '--version-file', info,
        '--manifest', os.path.join(HERE, 'CrispUI.manifest'),  # per-monitor DPI: sharp window from the start
        '--add-data', os.path.join(HERE, 'ttf') + os.pathsep + 'ttf',
        '--add-data', os.path.join(HERE, 'icon.png') + os.pathsep + '.',
        '--hidden-import', 'scipy.ndimage',
        '--distpath', DIST, '--workpath', WORK, '--specpath', WORK,
        os.path.join(HERE, 'crisp_ui_app.py')], check=True)

    out = shutil.make_archive(os.path.join(DIST, f'CrispUI-{ver}'), 'zip', DIST, 'CrispUI')
    with open(out, 'rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    with open(out + '.sha256', 'w', newline='\n') as f:
        f.write(f'{digest} *{os.path.basename(out)}\n')
    print(out, os.path.getsize(out) // 2**20, 'MB', digest)


if __name__ == '__main__':
    main()
