import psutil
import time
import os
import sys
import platform
from datetime import datetime
from collections import defaultdict
import argparse


class Colors:
    SUPPORTED = sys.stdout.isatty() and platform.system() != 'Windows'

    if SUPPORTED:
        HEADER = '\033[95m'
        BLUE = '\033[94m'
        CYAN = '\033[96m'
        GREEN = '\033[92m'
        YELLOW = '\033[91m'
        BOLD = '\033[1m'
        UNDERLINE = '\033[4m'
        END = '\033[0m'
    else:
        HEADER = BLUE = CYAN = GREEN = YELLOW = RED = BOLD = UNDERLINE = END = ''

class SystemMOnitor:
    def __init__(self, use_colors=True):
        self.use_colors = use_colors and Colors.SUPPORTED
        self.process_history = defaultdict(list)
        self.start_time = time.time()

    def clear_screen(self):
        os.system('cls' if platform.system() == 'Windows' else 'clear')

    def get_size(self, bytes_value, suffix='B'):
        try:
            bytes_value = float(bytes_value)
            factor = 1024
            for unit in ["", "K", "M", "G", "T", "P"]:
                if bytes_value < factor:
                    return f"{bytes_value:.2f} {unit}{suffix}"
                bytes_value /= factor
            return f"{bytes_value:.2f} P{suffix}"
        except (TypeError, ValueError):
            return "0.00 B"
    
    def create_bar(self, percentage, length=40):
        try:
            percentage = float(percentage)
            filled = int(length * percentage / 100)
            empty = length - filled

            filled_bar = '\u2588'
            empty_bar = '\u2591'
            bar = filled_bar + empty_bar
        
            if percentage >= 90 :
                color = Colors.RED
            elif percentage >= 70 :
                color = Colors.YELLOW
            else:
                color = Colors.GREEN

            if self.use_colors:
                return f"{color}[{bar}]{Colors.END} {percentage:.1f}%"
            return f"[{bar}] {percentage:.1f}%"
        except Exception as e:
            return f"[{'?' * length} N/A (Error: {e})]"
    
    def print_header(self, text):
        if self.use_colors:
            print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}")
            print(f"{Colors.BOLD}{Colors.CYAN}{text:^80}{Colors.END}")
            print(f"{Colors.BOLD}{Colors.CYAN}{'='*80}{Colors.END}\n")
        else:
            print(f"\n{'='*80}")
            print(f"{text:^80}")
            print(f"{'='*80}\n")

    def print_section(self, title):
        if self.use_colors:
            print(f"{Colors.BOLD}{Colors.YELLOW}[{title}]{Colors.END}")
        else:
            print(f"\n[{title}]")

    def get_system_info(self):
        uname = platform.uname()
        return {
            'system': uname.system,
            'node': uname.node,
            'release': uname.release,
            'version': uname.version,
            'machine': uname.machine,
            'processor': uname.processor or 'Unknown'
        }
    
    def get_boot_time(self):
        boot_timestamp = psutil.boot_time()
        boot_time = datetime.fromtimestamp(boot_timestamp)
        return boot_time.strftime("%Y-%m-%d %H:%M:%S")
    
    def get_uptime(self):
        boot_time = psutil.boot_time()
        uptime_seconds = time.time() - boot_time

        days = int(uptime_seconds // 86400)
        hours = int((uptime_seconds % 86400) // 3600)
        minutes = int((uptime_seconds % 3600) // 60)

        return f"{days}d {hours}h {minutes}m"
    
    def get_cpu_info(self):
        try:
            cpu_frequency = psutil.cpu_freq()
        except Exception:
            cpu_frequency = None
        try:    
            cpu_percent_per_core = psutil.cpu_percent(interval=1, percpu=True)
        except Exception:
            cpu_percent_per_core = [0.0]

        try:
            physical = psutil.cpu_count(logical=False)
            if physical is None or physical == 0:
                physical = psutil.cpu_count(logical=True) or 1
        except Exception:
            physical = 1
        
        try:
            total_cores = psutil.cpu_count(logical=True) or 1
        except Exception:
            total_cores = 1
        
        try:
            total_usage = psutil.cpu_percent(interval=0)
        except Exception:
            total_usage = 0.0

        return{
            'physical_core' : physical,
            'total_cores': total_cores,
            'max_frequency': cpu_frequency.max if cpu_frequency else 0,
            'min-frequency': cpu_frequency.min if cpu_frequency else 0,
            'current_frequency': cpu_frequency.current if cpu_frequency else 0,
            'total_usage': total_usage,
            'per_core_usage': cpu_percent_per_core
        }

    
    def get_memory_info(self):
        svmem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            'total': svmem.total,
            'available': svmem.available,
            'used': svmem.used,
            'percentage': svmem.percent,
            'swap_total': swap.total,
            'swap_used': swap.used,
            'swap_free': swap.free,
            'swap_percentage': swap.percent    
            }
    def get_disk_info(self):
        partitions = psutil.disk_partitions()
        disk_info = []

        for partition in partitions:
            try:
                partition_usage = psutil.disk_usage(partition.mountpoint)
                disk_info.append({
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'total': partition_usage.total,
                    'used': partition_usage.used,
                    'free': partition_usage.free,
                    'percentage': partition_usage.percent
                })
            except (PermissionError, OSError) as e:
                #skip partitions we can't access
                # common on windows
                continue
            except Exception as e:
                #skip any other error
                continue
        return disk_info
    def get_network_info(self):
        net_io = psutil.net_io_counters()

        return {
            'byte_Sent': net_io.bytes_sent,
            'byte_recieve': net_io.bytes_recv,
            'packets_sent': net_io.packets_sent,
            'packet_recieve': net_io.packets_recv,
            'errin': net_io.errin,
            'errout': net_io.errout,
            'dropin': net_io.dropin,
            'dropout': net_io.dropout
        }

    def get_top_processes(self, sort_by='cpu', limit=10):
        processes = []

        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status', 'username']):
            try:
                pinfo = proc.info
                pinfo['cpu_percent'] = pinfo.get('cpu_percent', 0.0) or 0.0
                pinfo['memory_percent'] = pinfo.get('memory_percent', 0.0) or 0.0
                processes.append(pinfo)
            
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

        #sort processes
        if sort_by == 'cpu':
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        else:
            processes.sort(key=lambda x: x['memory_percent'], reverse=True)

        return processes[:limit]
    
    def display_system_info(self):
        info = self.get_system_info()

        self.print_section("SYSTEM INFORMATION")
        print(f"System: {info['system']}")
        print(f"Node Name: {info['node']}")
        print(f"Rlease: {info['release']}")
        print(f"Machine: {info['machine']}")
        print(f"Processor: {info['processor']}")
        print(f"Boot Time: {self.get_boot_time()}")
        print(f"Uptime: {self.get_uptime()}")

    def display_cpu_info(self):
        try:
            cpu = self.get_cpu_info()

            self.print_section("CPU INFORMATION")

            physical_cores = cpu.get('physical_cores', 0)
            total_cores = cpu.get('total_cores', 0)

            print(f"Physical cores: {physical_cores}")
            print(f"Total cores: {total_cores}")
            
            max_freq = cpu.get('max_frequency', 0)
            curr_freq = cpu.get('current_frequency', 0)

            if max_freq > 0:
                print(f"Max Frequency: {float(max_freq):.2f} MHz")
            if curr_freq > 0:
                print(f"Current Frequency: {float(curr_freq):.2f} MHz")
            
            total_usage = float(cpu.get('total_usage', 0))
            print(f"\nTotal CPU Usage: {self.create_bar(total_usage)}")

            per_core = cpu.get('per_core_usage', [])
            if per_core and len(per_core) > 0:
                print(f"\nPer-Core Usage:")
                for i, percentage in enumerate(per_core):
                    print(f" Core {i:2d}: {self.create_bar(float(percentage), length=30)}")
        except Exception as e:
            print(f"Error displaying CPU info: {e}")
            import traceback
            traceback.print_exc()

    def display_memory_info(self):
        try:
            mem = self.get_memory_info()

            self.print_section("MEMORY INFORMATION")

            total = mem.get('total', 0)
            available = mem.get('available', 0)
            used = mem.get('used', 0)
            percentage = float(mem.get('percentage', 0))

            print(f"Total: {self.get_size(total)}")
            print(f"Available: {self.get_size(available)}")
            print(f"Used: {self.get_size(used)}")
            print(f"Memory Usage: {self.create_bar(percentage)}")

            swap_total = mem.get('swap_total', 0)
            if mem['swap_total'] > 0:
                swap_used = mem.get('swap_used', 0)
                swap_free = mem.get('swap_free', 0)
                swap_percentage = float(mem.get('swap_percentage', 0))

                print(f"\nSwap Memory:")
                print(f"Total: {self.get_size(swap_total)}")
                print(f"Used: {self.get_size(swap_used)}")
                print(f"Free: {self.get_size(swap_free)}")
                print(f"Swap Usage: {self.create_bar(swap_percentage)}")
        except Exception as e:
            print(f"Error displaying memory info: {e}")
            import traceback
            traceback.print_exc()

    def display_disk_info(self):
        try:
            disks = self.get_disk_info()

            self.print_section("DISK INFORMATON")

            for disk in disks:
                try:
                    device = str(disk.get('device', 'Unknown'))
                    mountpoint = str(disk.get('mountpoint', 'Unknown'))
                    fstype =  str(disk.get('fstype', 'Unknown'))
                    total = int(disk.get('total', 0))
                    used = int(disk.get('used', 0))
                    free = int(disk.get('free', 0))
                    percentage_raw = disk.get('percentage', 0)
                    try:
                        percentage = float(percentage_raw)
                    except (ValueError, TypeError):
                        percentage = 0.0

                    print(f"\nDevice: {'device'}")
                    print(f"Mountpoint: {'mountpoint'}")
                    print(f"File system type: {'fstype'}")
                    print(f"Total Size: {self.get_size('total')}")
                    print(f"Used: {self.get_size('used')}")
                    print(f"Free: {self.get_size('free')}")
                    print(f"Usage: {self.create_bar('percentage')}")
                except Exception as disk_error:
                    print(f"Error displaying disk: {disk_error}")
                    continue

        except Exception as e:
            print(f"Error displaying disk info: {e}")
            import traceback
            traceback.print_exc()
    def display_network_info(self):
        try:
            net = self.get_network_info()
            
            self.print_section("NETWORK INFORMATION")
            bytes_sent = int(net.get('bytes_sent', 0))
            bytes_recv = int(net.get('bytes_recv', 0))
            packets_sent = int(net.get('packets_sent', 0))
            packets_recv = int(net.get('packets_recv', 0))
            errin = int(net.get('errin', 0))
            errout = int(net.get('errout', 0))

            print(f"Byte Sent: {self.get_size('bytes_sent')}")
            print(f"Bytes Received: {self.get_size('bytes_recv')}")
            print(f"Packets Sent: {'packets_sent:,'}")
            print(f"Packets Received: {'packets_recv:,'}")

            if errin > 0 or errout > 0:
                if self.use_colors:
                    print(f"{Colors.RED}Errors In: {errin:,}{Colors.END}")
                    print(f"{Colors.RED}Errors out: {errout:,}{Colors.END}")
                else:
                    print(f"Errors In: {errin:,}")
                    print(f"Errors Out: {errout:,}")
        except Exception as e:
            print(f"Error displaying network info: {e}")
    
    def display_top_processes(self):
        try:
            self.print_section("TOP PROCESSES BY CPU")

            top_cpu = self.get_top_processes(sort_by='cpu', limit=10)
            print(f"{'PID':<8} {'User':<15} {'Name': <30} {'CPU%':<8} {'Memory%':<8} {'Status'}")
            print("-" * 90)

            for proc in top_cpu:
                pid = proc.get('pid', 0)
                user = str(proc.get('username', 'N/A'))[:14]
                name = str(proc.get('name', 0))[:29]
                cpu = float(proc.get('cpu_percent', 0))
                mem = float(proc.get('memory_percent', 0))
                status = str(proc.get('status', 'unknown'))

                #color code high CPU usage
                if self.use_colors and cpu > 50:
                    cpu_str = f"{Colors.RED}{cpu:5.1f}%{Colors.END}"
                elif self.use_colors and cpu > 25:
                    cpu_str = f"{Colors.YELLOW}{cpu:5.1f}%{Colors.END}"
                else:
                    cpu_str = f"{cpu:5.1f}"

                print(f"{pid:<8} {user:<15} {name:<30} {cpu_str:<15} {mem:5.1f}%  {status}")

            #showimg top memeory consumers
            self.print_section("TOP PROCESS BY MEMORY")

            top_mem = self.get_top_processes(sort_by='memeory', limit=10)

            print(f"{'PID':<8} {'User':<15} {'Name':<30} {'CPU%':<8} {'Memory%':<8} {'Status'}")
            print("-" * 90)

            for proc in top_mem:
                pid = proc.get('pid', 0)
                user = str(proc.get('username', 'N/A'))[:14]
                name = str(proc.get('name', 'Unknown'))[:29]
                cpu = float(proc.get('cpu_percent', 0))
                mem = float(proc.get('memory_percent', 0))
                status = str(proc.get('status', 'unknown'))

                if self.use_colors and mem > 10:
                    mem_str = f"{Colors.RED}{mem:5.1f}%{Colors.END}"
                elif self.use_colors and mem > 5:
                    mem_str = f"{Colors.YELLOW}{mem:5.1f}%{Colors.END}"
                else:
                    mem_str = f"{mem:5.1f}%"

                print(f"{pid:<8} {user:<15} {name:<30} {cpu:5.1f}%    {mem_str:<15} {status}")
        except Exception as e:
            print(f"Erros displaying process info : {e}")
            import traceback
            traceback.print_exc()

    def display_ascii_logo(self):
        logo = """
 ________  __     __  _______    ___       ___   _______ ____    ___
/  _____ | \ \   / / /  ____ |  |   \     /  |  / ____  \|   \   | |
| (_____    \ \ / /  | (_____   |    \   /   | | |    |  |  |\ \ | |
\______  \   \   /   \______  \ |    /^^^\   | | |    |  |  | \ \| |
_______) /    | |    _______) / |   |    |   | | |____/  |  |  \ | |
|_______/     |_|    |_______/  |___|    |___|  \_______/|__|   \__|

      
          Professional System Monitor v1.o

"""

        if self.use_colors:
            print(f"{Colors.CYAN}{Colors.BOLD}{logo}{Colors.END}")
        else:
            print(logo)


    def run_dashboard(self, refresh_rate=2):
        try:
            while True:
                self.clear_screen()
                self.display_ascii_logo()

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if self.use_colors:
                    print(f"{Colors.BOLD}Refresh Rate: {refresh_rate}s (Press Ctrl+C to exit){Colors.END}")
                else:
                    print(f"Timestamp: {timestamp}")
                    print(f"Refresh Rate: {refresh_rate}s (Press Ctrl+C to exit)")

                self.display_system_info()
                self.display_cpu_info()
                self.display_memory_info()
                self.display_disk_info()
                self.display_network_info()
                self.display_top_processes()

                print(f"\n{'-'*80}")
                time.sleep(refresh_rate)

        except KeyboardInterrupt:
            print(f"\n\n{Colors.GREEN if self.use_colors else ''}Monitoring stopped. Goodbye!{Colors.END if self.use_colors else ''}")
            sys.exit(0)


    def run_once(self):
        """Run once and then exit"""
        self.clear_screen()
        self.display_ascii_logo()

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"Timestamp: {timestamp}\n")

        self.display_system_info()
        self.display_cpu_info()
        self.display_memory_info()
        self.display_disk_info()
        self.display_network_info()
        self.display_top_processes()

        print(f"\n{'-'*80}")


    def export_report(self, filename="system_report.txt"):
        """Export system information to a text file"""
        original_colors = self.use_colors
        self.use_colors = False #Disable colors for a file export

        original_stdout = sys.stdout

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                sys.stdout = f

                print("SYSTEM MONITORING REPORT")
                print("=" * 80)
                print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")   
                print("=" * 80)

                self.display_system_info()
                self.display_cpu_info()
                self.display_memory_info()
                self.display_disk_info()
                self.display_network_info()
                self.display_top_processes()       

            sys.stdout = original_stdout
            self.use_colors = original_colors

            print(f"{Colors.GREEN if self.use_colors else ''} Report exported to: (filename){Colors.END if self.use_colors else ''}")
        except Exception as e:
            sys.stdout = original_stdout
            self.use_colors = original_colors
            print(f"{Colors.RED if self.use_colors else ''} Errors exporting report:{e}{Colors.END if self.use_colors else ''}")


def main():
    parser = argparse.ArgumentParser(
        description='SysMon - Professional Cross-Platform System Monitor',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    sysmon                            Run interactive dashboard (default)
    sysmon --once                     Show stats once and exit
    sysmon --refresh 5                Dashboard with 5-second refresh
    sysmon --export report.txt        Export report to file
    sysmon --no color                 Disable colored output
    
    """
    )

    parser.add_argument('--once', action='store_true', help='Display system info once and exit')
    parser.add_argument('--refresh', type=int, default=2, metavar='SECONDS', help='Refresh interval in seconds(default: 2)')
    parser.add_argument('--export', type=str, metavar='FILE', help='Export system report to file')
    parser.add_argument('--no-color', action='store_true', help='Disable colored output')
    parser.add_argument('--version', action='version', version='SysMon 1.0.0')

    args = parser.parse_args()


    #Create monitor instance
    monitor = SystemMOnitor(use_colors=not args.no_color)

    try:
        if args.export:
            monitor.export_report(args.export)
        elif args.once:
            monitor.run_once()
        else:
            monitor.run_dashboard(refresh_rate=args.refresh)
    except KeyboardInterrupt:
        print(f"\n{Colors.GREEN if monitor.use_colors else ''}Exiting...{Colors.END if monitor.use_colors else ''}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.RED if monitor.use_colors else ''}Error: {e}{Colors.END if monitor.use_colors else ''}")
        sys.exit(1)


if __name__ == "__main__":
    main()
    

















