import os
import sys
import platform
import requests
from dotenv import load_dotenv
from pathlib import Path
import time
from typing import List

# Load environment variables
load_dotenv()
API_URL = os.getenv("API_URL")

# Version and Author Info
VERSION = "2.0.0"
AUTHOR = "CodeLabWithOsman"
WHATSAPP = "0245222358"
FOLDER_NAME = "TikRemover"

# Color codes for terminal
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    """Display beautiful banner"""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║   ████████╗██╗██╗  ██╗██████╗ ███████╗███╗   ███╗         ║
║   ╚══██╔══╝██║██║ ██╔╝██╔══██╗██╔════╝████╗ ████║         ║
║      ██║   ██║█████╔╝ ██████╔╝█████╗  ██╔████╔██║         ║
║      ██║   ██║██╔═██╗ ██╔══██╗██╔══╝  ██║╚██╔╝██║         ║
║      ██║   ██║██║  ██╗██║  ██║███████╗██║ ╚═╝ ██║         ║
║      ╚═╝   ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝     ╚═╝         ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
{Colors.END}
{Colors.YELLOW}{Colors.BOLD}                    Version: {VERSION}{Colors.END}
{Colors.GREEN}                 Author: {AUTHOR}{Colors.END}
{Colors.BLUE}                WhatsApp: {WHATSAPP}{Colors.END}

{Colors.CYAN}{'─' * 60}{Colors.END}
"""
    print(banner)

def detect_platform():
    """Detect user's operating system and device"""
    system = platform.system()
    machine = platform.machine()
    
    print(f"{Colors.BOLD}🔍 Detecting System...{Colors.END}")
    time.sleep(0.5)
    
    if system == "Windows":
        platform_type = "Windows PC"
        icon = "💻"
    elif system == "Darwin":
        platform_type = "macOS"
        icon = "🍎"
    elif system == "Linux":
        if "android" in platform.platform().lower() or os.path.exists("/sdcard"):
            platform_type = "Android (Termux)"
            icon = "📱"
        else:
            platform_type = "Linux"
            icon = "🐧"
    else:
        platform_type = "Unknown"
        icon = "❓"
    
    print(f"{Colors.GREEN}✅ Platform Detected: {icon} {platform_type} ({machine}){Colors.END}\n")
    return system

def get_default_paths(system):
    """Get default save paths based on platform"""
    home = Path.home()
    
    if system == "Windows":
        return {
            "1": ("Desktop", home / "Desktop"),
            "2": ("Videos", home / "Videos"),
            "3": ("Downloads", home / "Downloads"),
            "4": ("Custom Path", None)
        }
    elif system == "Darwin":  # macOS
        return {
            "1": ("Desktop", home / "Desktop"),
            "2": ("Movies", home / "Movies"),
            "3": ("Downloads", home / "Downloads"),
            "4": ("Custom Path", None)
        }
    elif "android" in platform.platform().lower() or os.path.exists("/sdcard"):
        return {
            "1": ("Downloads", Path("/sdcard/Download")),
            "2": ("SD Card Root", Path("/sdcard")),
            "3": ("Custom Path", None)
        }
    else:  # Linux
        return {
            "1": ("Desktop", home / "Desktop"),
            "2": ("Videos", home / "Videos"),
            "3": ("Downloads", home / "Downloads"),
            "4": ("Custom Path", None)
        }

def select_save_location(system):
    """Interactive menu to select save location"""
    paths = get_default_paths(system)
    
    print(f"{Colors.BOLD}📁 Select Download Location:{Colors.END}\n")
    
    for key, (name, path) in paths.items():
        if path:
            print(f"{Colors.CYAN}  [{key}]{Colors.END} {name} ({path})")
        else:
            print(f"{Colors.CYAN}  [{key}]{Colors.END} {name}")
    
    print()
    choice = input(f"{Colors.YELLOW}Enter your choice [{'/'.join(paths.keys())}]: {Colors.END}").strip()
    
    if choice not in paths:
        print(f"{Colors.RED}❌ Invalid choice! Using Downloads as default.{Colors.END}")
        choice = "3"
    
    name, path = paths[choice]
    
    if path is None:
        custom_path = input(f"{Colors.YELLOW}Enter custom path: {Colors.END}").strip()
        path = Path(custom_path)
    
    # Create TikRemover folder
    final_path = path / FOLDER_NAME
    final_path.mkdir(parents=True, exist_ok=True)
    
    print(f"{Colors.GREEN}✅ Videos will be saved to: {final_path}{Colors.END}\n")
    return final_path

def parse_urls(input_text):
    """Parse URLs from comma-separated input or file"""
    urls = []
    
    # Check if input is a file path
    if os.path.isfile(input_text):
        print(f"{Colors.BLUE}📄 Reading URLs from file...{Colors.END}")
        with open(input_text, 'r') as f:
            content = f.read()
            urls = [url.strip() for url in content.replace('\n', ',').split(',') if url.strip()]
    else:
        # Parse comma-separated URLs
        urls = [url.strip() for url in input_text.split(',') if url.strip()]
    
    return urls

def download_tiktok_video(tiktok_url, save_path, index=1, total=1):
    """Download a single TikTok video"""
    try:
        if not API_URL:
            raise ValueError("API_URL not found in .env file!")

        print(f"{Colors.CYAN}{'─' * 60}{Colors.END}")
        print(f"{Colors.BOLD}🎬 Video {index}/{total}{Colors.END}")
        print(f"{Colors.BLUE}📎 URL: {tiktok_url[:50]}...{Colors.END}")
        
        # Fetch video info
        print(f"{Colors.YELLOW}⏳ Fetching video information...{Colors.END}")
        response = requests.get(API_URL, params={"url": tiktok_url}, timeout=30)
        response.raise_for_status()
        data = response.json()

        if not data.get("success"):
            print(f"{Colors.RED}❌ Failed to fetch video info{Colors.END}")
            return False

        video_info = data["data"]
        title = video_info.get('title', 'untitled')[:50]  # Limit title length
        author = video_info.get('author_nickname', 'unknown')
        duration = video_info.get('duration', 'N/A')
        
        print(f"{Colors.GREEN}✅ Video Info:{Colors.END}")
        print(f"   📝 Title: {title}")
        print(f"   👤 Author: {author}")
        print(f"   ⏱️  Duration: {duration}s")

        # Get download URL
        video_url = video_info.get("no_watermark_url")
        if not video_url:
            print(f"{Colors.RED}❌ No watermark-free URL available{Colors.END}")
            return False

        # Create safe filename
        safe_filename = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        if not safe_filename:
            safe_filename = f"tiktok_video_{index}"
        
        save_file = save_path / f"{safe_filename}.mp4"
        
        # Handle duplicate filenames
        counter = 1
        while save_file.exists():
            save_file = save_path / f"{safe_filename}_{counter}.mp4"
            counter += 1

        # Download video
        print(f"{Colors.YELLOW}⬇️  Downloading video...{Colors.END}")
        video_response = requests.get(video_url, stream=True, timeout=60)
        video_response.raise_for_status()
        
        total_size = int(video_response.headers.get('content-length', 0))
        
        with open(save_file, "wb") as f:
            if total_size:
                downloaded = 0
                for chunk in video_response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        progress = (downloaded / total_size) * 100
                        print(f"\r{Colors.YELLOW}   Progress: {progress:.1f}% ({downloaded}/{total_size} bytes){Colors.END}", end='')
                print()  # New line after progress
            else:
                f.write(video_response.content)

        print(f"{Colors.GREEN}🎉 Downloaded: {save_file.name}{Colors.END}")
        return True

    except requests.exceptions.Timeout:
        print(f"{Colors.RED}❌ Request timed out{Colors.END}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"{Colors.RED}❌ Network error: {e}{Colors.END}")
        return False
    except Exception as e:
        print(f"{Colors.RED}❌ Error: {e}{Colors.END}")
        return False

def main():
    """Main application flow"""
    clear_screen()
    print_banner()
    
    # Detect platform
    system = detect_platform()
    
    # Select save location
    save_path = select_save_location(system)
    
    print(f"{Colors.CYAN}{'─' * 60}{Colors.END}\n")
    
    # Get URLs input
    print(f"{Colors.BOLD}📥 Enter TikTok URLs:{Colors.END}")
    print(f"{Colors.YELLOW}   • Separate multiple URLs with commas{Colors.END}")
    print(f"{Colors.YELLOW}   • Or provide a file path containing URLs{Colors.END}\n")
    
    url_input = input(f"{Colors.CYAN}URLs or File Path: {Colors.END}").strip()
    
    if not url_input:
        print(f"{Colors.RED}❌ No input provided!{Colors.END}")
        return
    
    # Parse URLs
    urls = parse_urls(url_input)
    
    if not urls:
        print(f"{Colors.RED}❌ No valid URLs found!{Colors.END}")
        return
    
    print(f"\n{Colors.GREEN}✅ Found {len(urls)} URL(s) to download{Colors.END}\n")
    time.sleep(1)
    
    # Download all videos
    successful = 0
    failed = 0
    
    for i, url in enumerate(urls, 1):
        if download_tiktok_video(url, save_path, i, len(urls)):
            successful += 1
        else:
            failed += 1
        
        if i < len(urls):
            time.sleep(1)  # Brief pause between downloads
    
    # Summary
    print(f"\n{Colors.CYAN}{'═' * 60}{Colors.END}")
    print(f"{Colors.BOLD}📊 Download Summary:{Colors.END}")
    print(f"{Colors.GREEN}   ✅ Successful: {successful}{Colors.END}")
    if failed > 0:
        print(f"{Colors.RED}   ❌ Failed: {failed}{Colors.END}")
    print(f"{Colors.BLUE}   📁 Location: {save_path}{Colors.END}")
    print(f"{Colors.CYAN}{'═' * 60}{Colors.END}\n")
    
    print(f"{Colors.YELLOW}Thank you for using TikRemover! 🎉{Colors.END}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}⚠️  Operation cancelled by user{Colors.END}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}❌ Unexpected error: {e}{Colors.END}")
        sys.exit(1)
