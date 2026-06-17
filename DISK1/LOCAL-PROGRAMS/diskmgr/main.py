from sys import *
from time import *
from pathlib import *
from os import *
dir=Path.cwd()

print('논리 디스크 관리자에 연결 하는 중...')
sleep(1)
grandparent_path = dir.parent

print('지금 ARROWDOS시스템의 디스크 목록:')
for path in grandparent_path.iterdir():
    if path.is_dir():
        print('    ',path.name)