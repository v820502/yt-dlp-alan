import yt_dlp
import os
import logging

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("download_log.txt"),
        logging.StreamHandler()
    ]
)

# ==========================================
# 下載清單設定 (請在此處新增你要下載的任務)
# ==========================================
DOWNLOAD_TASKS = [
    # 範例：下載 MP3
    {
        'url': 'https://www.youtube.com/watch?v=VUQfT3gNT3g&t=2864s',
        'format': 'mp3',
        'is_playlist': False
    },
    {
        'url': 'https://www.youtube.com/watch?v=IRyJe-0Uie0&t=8461s',
        'format': 'mp3',
        'is_playlist': False
    },    
    # 範例：下載 MP4 (影片)
    # {
    #     'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ',
    #     'format': 'mp4',
    #     'is_playlist': False
    # },
    # 範例：下載播放清單 (MP3)
    # {
    #     'url': 'https://www.youtube.com/playlist?list=PL...',
    #     'format': 'mp3',
    #     'is_playlist': True
    # }
]

def get_opts(task_format, is_playlist):
    """
    根據格式和是否為播放清單回傳 yt-dlp 的設定選項
    """
    opts = {
        'ignoreerrors': True,  # 容錯：忽略錯誤繼續下載
        'no_warnings': True,
        'outtmpl': '%(title)s.%(ext)s', # 檔名格式
        'noplaylist': not is_playlist, # 是否允許下載播放清單
    }

    if task_format == 'mp3':
        opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
        })
    elif task_format == 'mp4':
        opts.update({
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
        })
    
    return opts

def run_downloads(tasks):
    if not tasks:
        logging.warning("沒有設定任何下載任務。請編輯腳本中的 DOWNLOAD_TASKS 清單。")
        return

    logging.info(f"開始處理 {len(tasks)} 個下載任務...")

    for i, task in enumerate(tasks, 1):
        url = task.get('url')
        fmt = task.get('format', 'mp4') # 預設 mp4
        is_playlist = task.get('is_playlist', False)

        if not url:
            logging.error(f"任務 #{i} 缺少 URL，跳過。")
            continue

        logging.info(f"[{i}/{len(tasks)}] 正在下載: {url} (格式: {fmt}, 清單: {is_playlist})")

        ydl_opts = get_opts(fmt, is_playlist)

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            logging.info(f"任務 #{i} 完成。")
        except Exception as e:
            logging.error(f"任務 #{i} 失敗: {str(e)}")

    logging.info("所有任務處理完畢。")

if __name__ == "__main__":
    # 檢查是否有 ffmpeg (簡單檢查)
    if os.system("ffmpeg -version > /dev/null 2>&1") != 0:
        logging.warning("警告: 系統中未偵測到 ffmpeg。MP3 轉換或 MP4 合併可能會失敗。")
        logging.warning("請使用 'brew install ffmpeg' 安裝 (macOS)。")

    run_downloads(DOWNLOAD_TASKS)
