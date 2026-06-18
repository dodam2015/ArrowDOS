try:
    import sys,os,time,subprocess,traceback,datetime,base64
    from tqdm import tqdm
    from pathlib import Path
    dir=Path.cwd()
    os.system('cls')
    print('\033[0m')
    os.system('cls')
    parent_name=Path.cwd().name
    def path_exists(path: str) -> bool:
        return os.path.exists(path) and os.path.isfile(path)

    with open(os.path.join(dir, 'SYS32','SYSF','openbtmn.arsys'), 'r', encoding='utf-8') as f:
        bootmn = f.readline().strip()

    if bootmn[0]=='t':
        subprocess.run([sys.executable, "SYS32/MAIN/main.py"])
    elif bootmn[0]=='f':
        pass


    print("\033[32mArrowDOS부팅매니저\033[34m-v1.1.1\033[0m")
    time.sleep(2)
    print("사용하실 부팅 모드를 선택하세요.")
    print("1.\033[36m일반 모드\033[0m")
    print("2.\033[31mDOS모드\033[0m")
    print("3.그 외 디스크로 부팅하기...")
    while True:
        bootmod=int(input("번호를 입력하세요:"))
        if bootmod==1:
            print("\033[36m일반 모드\033[0m를 선택하셨습니다.")
            print("\033[33m2\033[m초 후에 \033[36m일반 모드\033[0m로 진입합니다.")
            time.sleep(2)
            os.system("cls")
            subprocess.run([sys.executable, "SYS32/MAIN/main.py"])
            break
        elif bootmod==2:
            print("\033[31mDOS모드\033[0m를 선택하셨습니다.")
            print("\033[33m2\033[m초 후에 \033[31mDOS모드\033[0m로 진입합니다.")
            time.sleep(2)
            os.system("cls")
            subprocess.run([sys.executable, "SYS32/DOSmod/main.py"])
            break
        elif bootmod==3:
            print('그 외 디스크로 부팅합니다...')
            time.sleep(1)
            print('번호로 선택하세요:')
            dir2=Path.cwd().parent
            tmplist=[]
            tmp1=0
            for name in os.listdir(dir2):
                folder_path = os.path.join(dir2, name)
                if os.path.isdir(folder_path):
                    file_path = os.path.join(folder_path, "DISKINFO")
                    if os.path.isfile(file_path):
                        tmp1+=1
                        try:
                            with open(file_path, 'r', encoding='utf-8') as df:
                                disk_desc = df.readline().strip()
                        except:
                            disk_desc = name
                        print(f'     {tmp1}. {disk_desc} ({name})')
                        tmplist.append(name)
            
            if not tmplist:
                print("\033[31m부팅 가능한 디스크가 없습니다.\033[0m")
                time.sleep(1)
                continue
                
            tmp=int(input('번호: '))
            if 1 <= tmp <= len(tmplist):
                selected_folder = tmplist[tmp - 1]
                print('부팅 중...')
                time.sleep(1)
                os.system("cls")
                boot_path = os.path.join(dir2, selected_folder, 'mainboot.py')
                os.chdir(os.path.join(dir2, selected_folder))
                subprocess.run([sys.executable, boot_path])
                break
            else:
                print('선택한 번호가 목록에 없습니다.')
                time.sleep(1)
        else:
            print('입력한 번호를 재확인 하고 다시 입력해주세요.')
except(Exception,KeyboardInterrupt) as e:
    args = [sys.executable, os.path.join(dir,'SYS32','BSOD','main.py'), str(e)]
    subprocess.run(args)