import os
import time
import platform
import subprocess
from datetime import datetime
import psutil

# GPUtil 라이브러리는 NVIDIA GPU 전용으로 사용됩니다.
try:
    import GPUtil
    GPU_AVAILABLE = True
except ImportError:
    GPU_AVAILABLE = False

# --- ANSI 색상 코드 정의 ---
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
CLEAR_LINE = "\033[K"


def get_os_info():
    """현재 시스템의 OS 이름과 세부 버전을 가져옵니다."""
    system_os = platform.system()
    try:
        if system_os == "Windows":
            return f"Windows {platform.release()} (Build {platform.version()})"
        elif system_os == "Darwin":
            mac_ver = platform.mac_ver()[0]
            return f"macOS {mac_ver}"
        elif system_os == "Linux":
            try:
                info = platform.freedesktop_os_release()
                return info.get("PRETTY_NAME", f"Linux {platform.release()}")
            except AttributeError:
                return f"Linux {platform.release()}"
        else:
            return f"{system_os} {platform.release()}"
    except Exception:
        return f"{system_os} (버전 확인 불가)"


# OS 정보를 프로그램 시작 시 한 번만 조회하여 전역 변수에 저장합니다.
OS_INFO = get_os_info()


def reset_cursor():
    """화면을 지우지 않고 터미널 커서를 맨 위(0, 0)로 이동시킵니다."""
    print("\033[H", end="")


def clear_screen_once():
    """프로그램 시작 시 터미널을 한 번만 완전히 깨끗하게 지웁니다."""
    system_os = platform.system()
    if system_os == "Windows":
        os.system("cls")
        os.system("")  # 윈도우 콘솔에서 ANSI 탈출 코드가 동작하도록 활성화
    else:
        os.system("clear")


def get_size(bytes_value, suffix="B"):
    """바이트 단위를 읽기 쉬운 단위(KB, MB, GB 등)로 변환합니다."""
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes_value < factor:
            return f"{bytes_value:.2f} {unit}{suffix}"
        bytes_value /= factor


def get_generic_gpu_names():
    """NVIDIA 외에 Intel, AMD 등 시스템에 장착된 모든 GPU 이름을 가져옵니다."""
    gpu_names = []
    system_os = platform.system()
    try:
        if system_os == "Windows":
            cmd = "wmic path win32_VideoController get name"
            output = subprocess.check_output(cmd, shell=True, text=True)
            lines = [line.strip() for line in output.split("\n") if line.strip()]
            if len(lines) > 1:
                gpu_names = lines[1:]
        elif system_os == "Darwin":
            cmd = "system_profiler SPDisplaysDataType | grep 'Chipset Model'"
            output = subprocess.check_output(cmd, shell=True, text=True)
            for line in output.split("\n"):
                if "Chipset Model" in line:
                    gpu_names.append(line.split(":")[-1].strip())
        elif system_os == "Linux":
            cmd = "lspci | grep -i -E 'vga|3d|display'"
            output = subprocess.check_output(cmd, shell=True, text=True)
            for line in output.split("\n"):
                if line:
                    parts = line.split(":")
                    if len(parts) > 2:
                        gpu_names.append(parts[2].strip())
    except Exception:
        pass
    return gpu_names


def get_status_color(percent):
    """사용량 퍼센트에 따라 어울리는 색상을 반환합니다."""
    if percent < 50:
        return GREEN
    elif percent < 80:
        return YELLOW
    else:
        return RED


def make_progress_bar(percent, width=15):
    """퍼센트 수치에 따른 미려한 텍스트 프로그레스 바를 생성합니다."""
    filled_length = int(round(width * percent / 100))
    bar = "█" * filled_length + "░" * (width - filled_length)
    color = get_status_color(percent)
    return f"{color}[{bar}]{RESET}"


def print_system_status():
    """시스템 상태를 가져와 색상을 입혀 화면에 출력합니다."""
    print(f"{BLUE}{'=' * 60}{RESET}{CLEAR_LINE}")
    print(f" {BOLD}{CYAN}[실시간 시스템 상태 모니터]{RESET} - {YELLOW}{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{RESET}{CLEAR_LINE}")
    print(f"  {BOLD}운영체제(OS):{RESET} {GREEN}{OS_INFO}{RESET}{CLEAR_LINE}")
    print(f"{BLUE}{'=' * 60}{RESET}{CLEAR_LINE}")

    # 1. CPU 정보
    print(f"\n{BOLD}{MAGENTA}[1] CPU 상태{RESET}{CLEAR_LINE}")
    total_cpu_usage = psutil.cpu_percent(interval=None)
    cpu_cores_physical = psutil.cpu_count(logical=False)
    cpu_cores_logical = psutil.cpu_count(logical=True)
    cpu_freq = psutil.cpu_freq()
    
    # 전체 사용량
    total_bar = make_progress_bar(total_cpu_usage, width=20)
    print(f"  - 전체 CPU 사용량: {total_bar} {get_status_color(total_cpu_usage)}{total_cpu_usage:5.1f}%{RESET}{CLEAR_LINE}")
    print(f"  - 코어 수: 물리 {cpu_cores_physical}개 / 논리 {cpu_cores_logical}개{CLEAR_LINE}")
    if cpu_freq:
        print(f"  - CPU 클럭: {cpu_freq.current:.2f} MHz (최대: {cpu_freq.max:.2f} MHz){CLEAR_LINE}")
        
    # 각 코어별 사용량 개별 표시 (이 부분이 추가되었습니다!)
    print(f"  - 코어별 세부 사용량:{CLEAR_LINE}")
    per_cpu_usages = psutil.cpu_percent(interval=None, percpu=True)
    for idx, usage in enumerate(per_cpu_usages):
        core_bar = make_progress_bar(usage, width=10)
        # 4열(Column) 그리드로 깔끔하게 한 줄에 여러 코어를 출력하여 세로로 너무 길어지지 않게 만듭니다.
        # 터미널 창의 너비를 배려해 2~4개씩 한 줄에 배치합니다.
        end_char = "  |  " if (idx + 1) % 2 != 0 and (idx + 1) != len(per_cpu_usages) else f"{CLEAR_LINE}\n"
        print(f"    * Core {idx:2d}: {core_bar} {get_status_color(usage)}{usage:4.1f}%{RESET}", end=end_char)

    # 2. 메모리 정보
    print(f"\n{BOLD}{MAGENTA}[2] 메모리(RAM) 상태{RESET}{CLEAR_LINE}")
    svmem = psutil.virtual_memory()
    ram_bar = make_progress_bar(svmem.percent, width=20)
    print(f"  - 총 메모리: {get_size(svmem.total)}{CLEAR_LINE}")
    print(f"  - 사용 상태: {ram_bar} {get_status_color(svmem.percent)}{get_size(svmem.used)} ({svmem.percent}%){RESET}{CLEAR_LINE}")
    print(f"  - 여유 메모리: {get_size(svmem.available)}{CLEAR_LINE}")

    # 3. GPU 정보
    print(f"\n{BOLD}{MAGENTA}[3] GPU 상태{RESET}{CLEAR_LINE}")
    gpu_detected = False

    if GPU_AVAILABLE:
        try:
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu_detected = True
                for idx, gpu in enumerate(gpus):
                    load_percent = gpu.load * 100
                    gpu_bar = make_progress_bar(load_percent, width=15)
                    print(f"  - {GREEN}GPU {idx} (NVIDIA): {gpu.name}{RESET}{CLEAR_LINE}")
                    print(f"    * 사용량: {gpu_bar} {get_status_color(load_percent)}{load_percent:.1f}%{RESET}{CLEAR_LINE}")
                    print(f"    * 메모리: {gpu.memoryUsed}MB / {gpu.memoryTotal}MB ({gpu.memoryUtil * 100:.1f}%){CLEAR_LINE}")
                    print(f"    * 온도: {gpu.temperature}°C{CLEAR_LINE}")
        except Exception:
            pass

    if not gpu_detected:
        generic_gpus = get_generic_gpu_names()
        if generic_gpus:
            for idx, name in enumerate(generic_gpus):
                print(f"  - {GREEN}GPU {idx} (감지됨): {name}{RESET}{CLEAR_LINE}")
            print(f"    {YELLOW}* 참고: Intel/AMD 내장 그래픽 카드는 이름만 감지하며, 실시간 전력/사용량 정보는 지원하지 않습니다.{RESET}{CLEAR_LINE}")
        else:
            print(f"  - 감지된 내장/외장 GPU가 없습니다.{CLEAR_LINE}")

    # 4. 배터리 정보
    print(f"\n{BOLD}{MAGENTA}[4] 배터리 상태{RESET}{CLEAR_LINE}")
    battery = psutil.sensors_battery()
    if battery:
        plugged_str = f"{GREEN}충전 중 (전원 연결됨){RESET}" if battery.power_plugged else f"{YELLOW}배터리 사용 중{RESET}"
        percent = battery.percent
        bat_bar = make_progress_bar(percent, width=15)
        
        if battery.secsleft == psutil.POWER_TIME_UNLIMITED:
            time_left = "전원 연결됨 (제한 없음)"
        elif battery.secsleft == psutil.POWER_TIME_UNKNOWN:
            time_left = "계산 불가"
        else:
            hours = battery.secsleft // 3600
            mins = (battery.secsleft % 3600) // 60
            time_left = f"{hours}시간 {mins}분 남음"
            
        print(f"  - 잔량: {bat_bar} {get_status_color(100 - percent)}{percent}%{RESET} [{plugged_str}]{CLEAR_LINE}")
        print(f"  - 남은 시간: {time_left}{CLEAR_LINE}")
    else:
        print(f"  - 배터리 정보를 지원하지 않는 기기(데스크톱 등)입니다.{CLEAR_LINE}")

    # 5. 네트워크 정보
    print(f"\n{BOLD}{MAGENTA}[5] 네트워크 상태{RESET}{CLEAR_LINE}")
    net_io = psutil.net_io_counters()
    print(f"  - 총 보낸 데이터: {BLUE}{get_size(net_io.bytes_sent)}{RESET}{CLEAR_LINE}")
    print(f"  - 총 받은 데이터: {BLUE}{get_size(net_io.bytes_recv)}{RESET}{CLEAR_LINE}")


def main():
    try:
        # 최초 1회 실행 시 CPU 사용량이 0%로 나오는 현상을 방지하기 위한 예비 호출
        psutil.cpu_percent(interval=None, percpu=True)
        time.sleep(0.1)
        clear_screen_once()
        
        while True:
            reset_cursor()
            print_system_status()
            print("\n" + f"{BLUE}{'-' * 60}{RESET}" + CLEAR_LINE)
            print(f"  {BOLD}실시간으로 업데이트 중입니다...{RESET} (종료하려면 {RED}Ctrl+C{RESET}를 누르세요){CLEAR_LINE}", end="")
            time.sleep(1)
            
    except KeyboardInterrupt:
        print(f"\n\n{BOLD}{YELLOW}모니터링을 종료합니다.{RESET}")


if __name__ == "__main__":
    main()