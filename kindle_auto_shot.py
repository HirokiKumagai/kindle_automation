import pyautogui
import time
import os
from datetime import datetime
from PIL import Image
import numpy as np
import json
import sys
import logging
import subprocess

# ===== ログ設定 =====
def setup_logging():
    """ログ設定を初期化"""
    # ログファイル名を生成
    log_filename = f"kindle_automation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    # ログ設定
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"ログファイル: {log_filename}")
    return logger

# グローバルロガー
logger = setup_logging()

# ===== プログレスバー表示クラス =====
class ProgressBar:
    """プログレスバーを表示するクラス"""
    
    def __init__(self, total, width=50):
        self.total = total
        self.width = width
        self.current = 0
        self.start_time = time.time()
    
    def update(self, current, message=""):
        """プログレスバーを更新"""
        self.current = current
        progress = current / self.total if self.total > 0 else 0
        
        # プログレスバーの表示
        filled = int(self.width * progress)
        bar = "█" * filled + "░" * (self.width - filled)
        
        # 経過時間と推定残り時間を計算
        elapsed_time = time.time() - self.start_time
        if current > 0:
            estimated_total_time = elapsed_time * self.total / current
            remaining_time = estimated_total_time - elapsed_time
            time_str = f"残り時間: {remaining_time:.1f}分"
        else:
            time_str = "残り時間: 計算中..."
        
        # 進捗率
        percentage = progress * 100
        
        # 表示
        print(f"\r進捗: [{bar}] {percentage:.1f}% ({current}/{self.total}) - {time_str} - {message}", end="", flush=True)
        
        if current >= self.total:
            print()  # 最後に改行
    
    def finish(self, message="完了"):
        """プログレスバーを完了状態にする"""
        elapsed_time = time.time() - self.start_time
        print(f"\n{message} - 総時間: {elapsed_time:.1f}秒")

# ===== 設定ファイル管理クラス =====
class ConfigManager:
    """設定ファイルの管理を行うクラス"""
    
    def __init__(self, config_file="kindle_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def get_default_config(self):
        """デフォルト設定を取得"""
        return {
            "auto_detect_end": True,
            "max_pages": 1000,
            "interval": 1.5,
            "output_dir": "~/Downloads/Kindle_Python_Shots",
            "failsafe": True,
            "duplicate_threshold": 0.98,
            "auto_cleanup_duplicates": True,
            "cleanup_duplicate_count": 5,
            "auto_convert_to_pdf": True,
            "pdf_quality": "high",
            "auto_enhance_images": False,
            "enhancement_level": "medium",
            "auto_extract_text": False,
            "ocr_language": "jpn",
            "save_text_files": True,
            "target_display": None,
            "target_window": "Kindle",
            "window_region": [1920, 37, 1512, 945],
            "auto_focus_kindle": True,
            "auto_move_mouse": True,
            "page_turn_method": "click",
            "page_turn_click_x_ratio": 0.92,
            "auto_detect_window_region": True,
            "verify_frontmost": True,
            "refocus_wait": 1.5
        }
    
    def load_config(self):
        """設定ファイルを読み込み"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                print(f"設定ファイルを読み込みました: {self.config_file}")
                return config
            else:
                print("設定ファイルが見つかりません。デフォルト設定を使用します。")
                return self.get_default_config()
        except Exception as e:
            print(f"設定ファイル読み込みエラー: {e}")
            print("デフォルト設定を使用します。")
            return self.get_default_config()
    
    def save_config(self):
        """設定をファイルに保存"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            print(f"設定を保存しました: {self.config_file}")
            return True
        except Exception as e:
            print(f"設定保存エラー: {e}")
            return False
    
    def get(self, key, default=None):
        """設定値を取得"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """設定値を設定"""
        self.config[key] = value
    
    def update_config(self, new_config):
        """設定を一括更新"""
        self.config.update(new_config)
    
    def reset_to_default(self):
        """デフォルト設定にリセット"""
        self.config = self.get_default_config()
        print("設定をデフォルトにリセットしました。")

# グローバル設定マネージャー
config_manager = ConfigManager()

# ===== 設定項目（設定ファイルから読み込み） =====
AUTO_DETECT_END = config_manager.get("auto_detect_end", True)
MAX_PAGES = config_manager.get("max_pages", 1000)
INTERVAL = config_manager.get("interval", 1.5)
OUTPUT_DIR = os.path.expanduser(config_manager.get("output_dir", "~/Downloads/Kindle_Python_Shots"))
FAILSAFE = config_manager.get("failsafe", True)
DUPLICATE_THRESHOLD = config_manager.get("duplicate_threshold", 0.98)

# クリーンアップ設定
AUTO_CLEANUP_DUPLICATES = config_manager.get("auto_cleanup_duplicates", True)
CLEANUP_DUPLICATE_COUNT = config_manager.get("cleanup_duplicate_count", 5)

# PDF変換設定
AUTO_CONVERT_TO_PDF = config_manager.get("auto_convert_to_pdf", True)
PDF_QUALITY = config_manager.get("pdf_quality", "high")

# 画像品質向上設定
AUTO_ENHANCE_IMAGES = config_manager.get("auto_enhance_images", True)
ENHANCEMENT_LEVEL = config_manager.get("enhancement_level", "medium")  # "low", "medium", "high"

# OCR設定
AUTO_EXTRACT_TEXT = config_manager.get("auto_extract_text", False)
OCR_LANGUAGE = config_manager.get("ocr_language", "jpn")  # "jpn"=日本語, "eng"=英語
SAVE_TEXT_FILES = config_manager.get("save_text_files", True)

# ディスプレイ・ウィンドウ設定
TARGET_DISPLAY = config_manager.get("target_display", None)
TARGET_WINDOW = config_manager.get("target_window", "Kindle")
WINDOW_REGION = tuple(config_manager.get("window_region", [1920, 37, 1512, 945]))

# 自動化設定
AUTO_FOCUS_KINDLE = config_manager.get("auto_focus_kindle", True)
AUTO_MOVE_MOUSE = config_manager.get("auto_move_mouse", True)
PAGE_TURN_METHOD = config_manager.get("page_turn_method", "keyboard")
# クリック方式でページ送りする際の X 座標（ウィンドウ幅に対する比率）
PAGE_TURN_CLICK_X_RATIO = config_manager.get("page_turn_click_x_ratio", 0.92)
# 実行時に Kindle ウィンドウ位置を実測して window_region を上書きするか
AUTO_DETECT_WINDOW_REGION = config_manager.get("auto_detect_window_region", True)
# 撮影のたびに Kindle が最前面かを検証し、外れていれば復帰させるか
VERIFY_FRONTMOST = config_manager.get("verify_frontmost", True)
# 再フォーカス後、画面が落ち着くまでの待機時間（秒）
REFOCUS_WAIT = config_manager.get("refocus_wait", 1.5)
# Kindle のアプリ名とプロセス名（Kindle 7.x はアプリ名とプロセス名が異なる）
KINDLE_APP_NAME = "Amazon Kindle"
KINDLE_PROCESS_NAME = "Kindle"
# ===================

def calculate_image_similarity(img1, img2):
    """
    2つの画像の類似度を計算する関数
    戻り値: 0.0-1.0の値（1.0が完全に同じ）
    """
    try:
        # 画像を同じサイズにリサイズ
        img1_resized = img1.resize((100, 100))
        img2_resized = img2.resize((100, 100))
        
        # グレースケールに変換
        img1_gray = img1_resized.convert('L')
        img2_gray = img2_resized.convert('L')
        
        # NumPy配列に変換
        arr1 = np.array(img1_gray)
        arr2 = np.array(img2_gray)
        
        # 類似度を計算（1 - 正規化された差の平均）
        diff = np.abs(arr1.astype(float) - arr2.astype(float))
        similarity = 1.0 - (np.mean(diff) / 255.0)
        
        return similarity
    except Exception as e:
        print(f"画像比較エラー: {e}")
        return 0.0

def cleanup_duplicate_files(session_dir, duplicate_count):
    """
    重複ファイルを削除する関数
    """
    try:
        if not AUTO_CLEANUP_DUPLICATES:
            print("クリーンアップ機能が無効になっています。")
            return
        
        # imagesフォルダ内の画像ファイルを取得
        images_dir = os.path.join(session_dir, "images")
        image_files = [f for f in os.listdir(images_dir) if f.endswith('.png')]
        image_files.sort()  # ファイル名順でソート
        
        if len(image_files) <= duplicate_count:
            print(f"警告: 削除対象のファイル数({len(image_files)})が削除予定数({duplicate_count})以下です。")
            return
        
        # 最後のN枚を削除
        files_to_delete = image_files[-duplicate_count:]
        deleted_count = 0
        
        print(f"\n【クリーンアップ】重複ファイルを削除します...")
        for file_name in files_to_delete:
            file_path = os.path.join(images_dir, file_name)
            try:
                os.remove(file_path)
                print(f"  削除: {file_name}")
                deleted_count += 1
            except Exception as e:
                print(f"  削除エラー {file_name}: {e}")
        
        print(f"【クリーンアップ完了】{deleted_count}個の重複ファイルを削除しました。")
        print(f"残りファイル数: {len(image_files) - deleted_count}個")
        
    except Exception as e:
        print(f"クリーンアップエラー: {e}")

def convert_to_pdf(session_dir, book_title="Kindle_Book"):
    """
    スクリーンショットをPDFに変換する関数
    """
    try:
        if not AUTO_CONVERT_TO_PDF:
            print("PDF変換機能が無効になっています。")
            return None
        
        import fitz  # PyMuPDF
        
        # imagesフォルダ内の画像ファイルを取得
        images_dir = os.path.join(session_dir, "images")
        image_files = [f for f in os.listdir(images_dir) if f.endswith('.png')]
        image_files.sort()  # ファイル名順でソート
        
        if not image_files:
            print("PDF変換エラー: 画像ファイルが見つかりません。")
            return None
        
        print(f"\n【PDF変換】{len(image_files)}個の画像をPDFに変換します...")
        
        # PDF作成
        pdf = fitz.open()
        
        for i, img_file in enumerate(image_files, 1):
            img_path = os.path.join(images_dir, img_file)
            
            try:
                # 画像を開く
                img = Image.open(img_path)
                
                # PDF品質に応じて画像サイズを調整
                if PDF_QUALITY == "low":
                    img = img.resize((img.width // 2, img.height // 2), Image.Resampling.LANCZOS)
                elif PDF_QUALITY == "medium":
                    img = img.resize((int(img.width * 0.75), int(img.height * 0.75)), Image.Resampling.LANCZOS)
                # "high"の場合は元のサイズを維持
                
                # PDFページを作成
                pdf_page = pdf.new_page(width=img.width, height=img.height)
                
                # 画像をPDFページに挿入
                pdf_page.insert_image(fitz.Rect(0, 0, img.width, img.height), filename=img_path)
                
                print(f"  変換中: {img_file} ({i}/{len(image_files)})")
                
            except Exception as e:
                print(f"  変換エラー {img_file}: {e}")
                continue
        
        # PDF保存（pdfsフォルダに）
        pdfs_dir = os.path.join(session_dir, "pdfs")
        pdf_path = os.path.join(pdfs_dir, f"{book_title}.pdf")
        pdf.save(pdf_path)
        pdf.close()
        
        print(f"【PDF変換完了】{pdf_path} に保存しました。")
        print(f"変換されたページ数: {len(pdf)}ページ")
        
        return pdf_path
        
    except ImportError:
        print("PDF変換エラー: PyMuPDFがインストールされていません。")
        print("インストール方法: pip install PyMuPDF")
        return None
    except Exception as e:
        print(f"PDF変換エラー: {e}")
        return None

def enhance_image(image, level="medium"):
    """
    画像の品質を向上させる関数
    """
    try:
        if not AUTO_ENHANCE_IMAGES:
            return image
        
        from PIL import ImageEnhance, ImageFilter
        import cv2
        import numpy as np
        
        # PIL画像をOpenCV形式に変換
        img_array = np.array(image)
        
        # レベルに応じた処理
        if level == "low":
            # 軽微な調整
            # コントラスト調整
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.1)
            
            # シャープネス調整
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.05)
            
        elif level == "medium":
            # 中程度の調整
            # コントラスト調整
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.2)
            
            # シャープネス調整
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.1)
            
            # ノイズ除去（軽微）
            image = image.filter(ImageFilter.MedianFilter(size=3))
            
        elif level == "high":
            # 高品質調整
            # コントラスト調整
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.3)
            
            # シャープネス調整
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.2)
            
            # ノイズ除去
            image = image.filter(ImageFilter.MedianFilter(size=3))
            
            # OpenCVを使用した追加処理
            img_array = np.array(image)
            
            # ガウシアンブラーでノイズ除去
            img_array = cv2.GaussianBlur(img_array, (3, 3), 0)
            
            # アンシャープマスクでシャープネス向上
            gaussian = cv2.GaussianBlur(img_array, (0, 0), 2.0)
            img_array = cv2.addWeighted(img_array, 1.5, gaussian, -0.5, 0)
            
            # コントラスト調整（CLAHE）
            if len(img_array.shape) == 3:
                lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                lab[:, :, 0] = clahe.apply(lab[:, :, 0])
                img_array = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
            
            # OpenCV配列をPIL画像に変換
            image = Image.fromarray(img_array)
        
        logger.info(f"画像品質向上完了: レベル={level}")
        return image
        
    except ImportError as e:
        logger.warning(f"画像品質向上ライブラリが不足: {e}")
        return image
    except Exception as e:
        logger.error(f"画像品質向上エラー: {e}")
        return image

def extract_text_from_image(image, language="jpn"):
    """
    画像からテキストを抽出する関数（OCR）
    """
    try:
        if not AUTO_EXTRACT_TEXT:
            return ""
        
        import pytesseract
        
        # 画像をOCR用に最適化
        # グレースケール変換
        if image.mode != 'L':
            image = image.convert('L')
        
        # テキスト抽出
        text = pytesseract.image_to_string(image, lang=language)
        
        # テキストのクリーニング
        text = text.strip()
        
        logger.info(f"OCR完了: {len(text)}文字を抽出")
        return text
        
    except ImportError:
        logger.warning("OCRライブラリ（pytesseract）がインストールされていません。")
        return ""
    except Exception as e:
        logger.error(f"OCRエラー: {e}")
        return ""

def save_text_to_file(session_dir, page_num, text):
    """
    抽出したテキストをファイルに保存する関数
    """
    try:
        if not SAVE_TEXT_FILES or not text.strip():
            return
        
        # テキストファイル名を生成
        text_filename = f"page_{page_num:04d}.txt"
        text_filepath = os.path.join(session_dir, text_filename)
        
        # テキストを保存
        with open(text_filepath, 'w', encoding='utf-8') as f:
            f.write(text)
        
        logger.info(f"テキスト保存完了: {text_filename}")
        
    except Exception as e:
        logger.error(f"テキスト保存エラー: {e}")

def get_display_info():
    """
    利用可能なディスプレイ情報を取得する関数
    """
    try:
        # macOS用のディスプレイ情報取得
        import subprocess
        result = subprocess.run(['system_profiler', 'SPDisplaysDataType'], 
                              capture_output=True, text=True)
        print("\n=== ディスプレイ情報 ===")
        print("現在の画面サイズ:", pyautogui.size())
        print("マウス位置:", pyautogui.position())
        
        # 簡単なディスプレイ情報
        screen_width, screen_height = pyautogui.size()
        print(f"メインディスプレイ: {screen_width}x{screen_height}")
        return [(0, 0, screen_width, screen_height)]
    except Exception as e:
        print(f"ディスプレイ情報取得エラー: {e}")
        return []

def get_window_info():
    """
    利用可能なウィンドウ情報を取得する関数
    """
    try:
        import pygetwindow as gw
        windows = gw.getAllWindows()
        print("\n=== 利用可能なウィンドウ ===")
        kindle_windows = []
        for i, window in enumerate(windows):
            if window.title.strip():  # タイトルが空でないウィンドウのみ表示
                print(f"{i}: {window.title} - {window.width}x{window.height} at ({window.left}, {window.top})")
                if 'kindle' in window.title.lower():
                    kindle_windows.append(window)
        return windows
    except Exception as e:
        print(f"ウィンドウ情報取得エラー: {e}")
        return []

def focus_kindle_window():
    """
    Kindleウィンドウを最前面に移動する関数
    """
    try:
        # まずpygetwindowで試行
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle("Kindle")
            if windows:
                kindle_window = windows[0]
                kindle_window.activate()
                print(f"Kindleウィンドウを最前面に移動しました: {kindle_window.title}")
                time.sleep(1)
                return True
        except:
            pass
        
        # pygetwindowが失敗した場合、AppleScriptで試行
        import subprocess
        result = subprocess.run(['osascript', '-e', '''
            tell application "Amazon Kindle"
                activate
            end tell
        '''], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("Kindleアプリを最前面に移動しました（AppleScript）")
            time.sleep(2)  # アプリがアクティブになるまで待機
            return True
        else:
            print("警告: Kindleアプリが見つかりません。")
            return False
    except Exception as e:
        print(f"Kindleウィンドウのフォーカスエラー: {e}")
        return False

def move_mouse_to_kindle():
    """
    マウスカーソルをKindleウィンドウの中央に移動し、クリックしてフォーカスを当てる関数
    """
    try:
        if WINDOW_REGION is not None:
            x, y, width, height = WINDOW_REGION
            # Kindleウィンドウの中央座標を計算
            center_x = x + width // 2
            center_y = y + height // 2
            
            # マウスを移動
            pyautogui.moveTo(center_x, center_y, duration=0.5)
            print(f"マウスカーソルをKindleウィンドウの中央に移動しました: ({center_x}, {center_y})")
            
            # クリックしてKindleアプリにフォーカスを当てる
            pyautogui.click(center_x, center_y)
            print(f"Kindleウィンドウをクリックしてフォーカスを当てました")
            time.sleep(0.5)  # フォーカスが確実に当たるまで待機
            
            return True
        else:
            print("警告: ウィンドウ領域が指定されていません。")
            return False
    except Exception as e:
        print(f"マウス移動・クリックエラー: {e}")
        return False

def turn_page():
    """
    ページをめくる関数（フォーカスは既に当たっている前提）
    """
    try:
        if PAGE_TURN_METHOD == "keyboard":
            # キーボードでページ送り（フォーカスは既に当たっている）
            pyautogui.press('right')
            print(f"  ページ送り: 右矢印キー")
        elif PAGE_TURN_METHOD == "click":
            # クリックでページ送り（Kindleウィンドウの右側をクリック）
            if WINDOW_REGION is not None:
                x, y, width, height = WINDOW_REGION
                # 右端から 50px 付近は Kindle 7.x (com.amazon.Lassen) で
                # クリックが無反応になる不感帯のため、幅の 92% 地点を叩く
                click_x = x + int(width * PAGE_TURN_CLICK_X_RATIO)
                click_y = y + height // 2  # 縦の中央
                pyautogui.click(click_x, click_y)
                print(f"  ページ送り: クリック ({click_x}, {click_y})")
            else:
                # フォールバック: キーボード
                pyautogui.press('right')
                print(f"  ページ送り: 右矢印キー (フォールバック)")
        return True
    except Exception as e:
        print(f"  ページ送りエラー: {e}")
        return False

def detect_kindle_window_region():
    """
    Kindle の本文ウィンドウ領域を AppleScript で実測する関数

    Kindle は高さ 33px 程度のオーバーレイウィンドウも持つため、
    front window ではなく「面積が最大のウィンドウ」を本文ウィンドウとみなす。

    戻り値: (x, y, width, height) / 取得できなければ None
    """
    script = '''
    tell application "System Events"
        tell process "Kindle"
            set out to ""
            repeat with wn in windows
                set p to position of wn
                set s to size of wn
                set out to out & (item 1 of p as string) & "," & (item 2 of p as string) & "," & ¬
                                 (item 1 of s as string) & "," & (item 2 of s as string) & linefeed
            end repeat
            return out
        end tell
    end tell
    '''
    try:
        result = subprocess.run(
            ['osascript', '-e', script], capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            logger.warning(f"ウィンドウ実測に失敗: {result.stderr.strip()}")
            return None

        candidates = []
        for line in result.stdout.strip().splitlines():
            parts = line.strip().split(',')
            if len(parts) != 4:
                continue
            try:
                x, y, w, h = (int(v) for v in parts)
            except ValueError:
                continue
            # オーバーレイ（極端に低いウィンドウ）は除外
            if w > 200 and h > 200:
                candidates.append((w * h, (x, y, w, h)))

        if not candidates:
            logger.warning("Kindle の本文ウィンドウが見つかりませんでした")
            return None

        return max(candidates)[1]
    except Exception as e:
        logger.warning(f"ウィンドウ実測エラー: {e}")
        return None


def get_frontmost_process_name():
    """
    現在最前面にあるプロセス名を返す関数

    戻り値: プロセス名 / 取得できなければ None
    """
    try:
        result = subprocess.run(
            ['osascript', '-e',
             'tell application "System Events" to return name of first process whose frontmost is true'],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip()
    except Exception:
        return None


def ensure_kindle_frontmost(max_retry=3):
    """
    Kindle が最前面にあることを保証する関数

    他アプリ（ターミナル等）が前面に出ると、Kindle ではなくそのアプリを
    撮影・クリックしてしまうため、撮影の直前に毎回検証する。

    戻り値: 最前面が Kindle なら True / 復帰できなければ False
    """
    if not VERIFY_FRONTMOST:
        return True

    for attempt in range(max_retry):
        front = get_frontmost_process_name()
        if front == KINDLE_PROCESS_NAME:
            return True

        logger.warning(
            f"Kindle が最前面ではありません (最前面: {front})。再フォーカスします "
            f"({attempt + 1}/{max_retry})"
        )
        print(f"  ⚠ 最前面が '{front}' です。Kindleに再フォーカスします...")
        subprocess.run(
            ['osascript', '-e', f'tell application "{KINDLE_APP_NAME}" to activate'],
            capture_output=True, text=True
        )
        time.sleep(REFOCUS_WAIT)

    front = get_frontmost_process_name()
    if front == KINDLE_PROCESS_NAME:
        return True

    logger.error(f"Kindle を最前面に復帰できませんでした (最前面: {front})")
    return False


def get_target_region():
    """
    撮影対象の領域を取得する関数
    """
    global WINDOW_REGION

    # Kindle ウィンドウを実測する（ディスプレイ構成の変化に追従するため既定で有効）
    if AUTO_DETECT_WINDOW_REGION and TARGET_WINDOW == "Kindle":
        detected = detect_kindle_window_region()
        if detected is not None:
            if WINDOW_REGION is not None and tuple(WINDOW_REGION) != detected:
                print(f"設定値 {tuple(WINDOW_REGION)} を実測値 {detected} で置き換えます")
                logger.info(f"WINDOW_REGION を実測値で更新: {WINDOW_REGION} -> {detected}")
            else:
                print(f"Kindleウィンドウを実測しました: {detected}")
            WINDOW_REGION = detected
            return detected
        print("警告: ウィンドウの実測に失敗しました。設定値にフォールバックします。")

    # 手動で座標が指定されている場合
    if WINDOW_REGION is not None:
        print(f"手動指定の領域を使用: {WINDOW_REGION}")
        return WINDOW_REGION

    # 特定のウィンドウが指定されている場合
    if TARGET_WINDOW is not None:
        try:
            import pygetwindow as gw
            windows = gw.getWindowsWithTitle(TARGET_WINDOW)
            if windows:
                window = windows[0]
                region = (window.left, window.top, window.width, window.height)
                print(f"ウィンドウ '{TARGET_WINDOW}' の領域を使用: {region}")
                return region
            else:
                print(f"警告: ウィンドウ '{TARGET_WINDOW}' が見つかりません。全画面を使用します。")
        except Exception as e:
            print(f"ウィンドウ取得エラー: {e}")
    
    # 特定のディスプレイが指定されている場合
    if TARGET_DISPLAY is not None:
        try:
            # 現在はメインディスプレイのみ対応
            if TARGET_DISPLAY == 0:
                screen_width, screen_height = pyautogui.size()
                region = (0, 0, screen_width, screen_height)
                print(f"メインディスプレイの領域を使用: {region}")
                return region
            else:
                print(f"警告: ディスプレイ {TARGET_DISPLAY} は現在サポートされていません。全画面を使用します。")
        except Exception as e:
            print(f"ディスプレイ取得エラー: {e}")
    
    # デフォルト: 全画面
    print("全画面を使用します。")
    return None

def main():
    """
    Kindleのスクリーンショットを自動で撮影するメイン関数
    """
    logger.info("Kindleスクリーンショット自動化スクリプトを開始")
    print(">>> Kindleスクリーンショット自動化スクリプト <<<")
    
    # 新機能の状態を表示
    print("\n【機能状態】")
    print(f"  📸 画像品質向上: {'有効' if AUTO_ENHANCE_IMAGES else '無効'} (レベル: {ENHANCEMENT_LEVEL})")
    print(f"  📝 OCR機能: {'有効' if AUTO_EXTRACT_TEXT else '無効'} (言語: {OCR_LANGUAGE})")
    print(f"  📄 PDF変換: {'有効' if AUTO_CONVERT_TO_PDF else '無効'} (品質: {PDF_QUALITY})")
    print(f"  🧹 自動クリーンアップ: {'有効' if AUTO_CLEANUP_DUPLICATES else '無効'}")
    
    # PyAutoGUIの設定
    pyautogui.FAILSAFE = FAILSAFE
    if FAILSAFE:
        print("\n【安全機能】マウスを画面左上に移動すると緊急停止します。")

    # ディスプレイ・ウィンドウ情報を表示
    get_display_info()
    get_window_info()
    
    # 撮影対象の領域を取得
    target_region = get_target_region()

    # 保存先フォルダを作成（タイムスタンプ付き）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = os.path.join(OUTPUT_DIR, f"session_{timestamp}")
    os.makedirs(session_dir, exist_ok=True)
    
    # サブフォルダを作成
    images_dir = os.path.join(session_dir, "images")
    texts_dir = os.path.join(session_dir, "texts")
    pdfs_dir = os.path.join(session_dir, "pdfs")
    
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(texts_dir, exist_ok=True)
    os.makedirs(pdfs_dir, exist_ok=True)
    
    logger.info(f"セッションディレクトリを作成: {session_dir}")
    logger.info(f"  - 画像フォルダ: {images_dir}")
    logger.info(f"  - テキストフォルダ: {texts_dir}")
    logger.info(f"  - PDFフォルダ: {pdfs_dir}")
    print(f"ファイルを {session_dir} に整理して保存します。")
    print(f"  📸 画像: images/ フォルダ")
    print(f"  📝 テキスト: texts/ フォルダ")
    print(f"  📄 PDF: pdfs/ フォルダ")

    # Kindleウィンドウを自動で最前面に移動
    if AUTO_FOCUS_KINDLE and TARGET_WINDOW == "Kindle":
        print("\n【自動フォーカス】Kindleウィンドウを最前面に移動します...")
        if not focus_kindle_window():
            print("Kindleウィンドウが見つかりません。手動でKindleアプリを開いてください。")
            print("3秒待機します...")
            time.sleep(3)
    
    # マウスカーソルをKindleウィンドウに移動し、クリックしてフォーカスを当てる
    if AUTO_MOVE_MOUSE and TARGET_WINDOW == "Kindle":
        print("\n【マウス移動・フォーカス】マウスカーソルをKindleウィンドウに移動し、フォーカスを当てます...")
        move_mouse_to_kindle()

    # ユーザーに準備を促す
    print("\n【重要】3秒後に処理を開始します。")
    if TARGET_WINDOW == "Kindle":
        print("Kindleウィンドウのみを撮影します。")
    print("撮影したいページを開いてください。")
    print("【注意】処理中はマウスやキーボードを操作しないでください。")
    if AUTO_DETECT_END:
        print("【自動終了】同じページが5回続いた場合、自動的に終了します。")
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    print("開始！")

    # 変数を初期化
    duplicate_count = 0
    max_duplicates = 5  # 連続で同じページが5回続いたら終了
    
    # プログレスバーを初期化（最大ページ数で初期化）
    progress_bar = ProgressBar(MAX_PAGES, width=40)
    
    try:
        # 撮影領域を使用
        kindle_region = target_region

        previous_screenshot = None

        for i in range(1, MAX_PAGES + 1):
            # ゼロ埋めしたファイルパスを生成（imagesフォルダに保存）
            file_path = os.path.join(images_dir, f"page_{i:04d}.png")

            # 撮影前に Kindle が最前面であることを保証する
            # （他アプリが前面に出ると、そのアプリを撮影してしまうため）
            if not ensure_kindle_frontmost():
                print("\n【中断】Kindleを最前面に復帰できないため処理を終了します。")
                logger.error(f"ページ {i} でフォーカス復帰に失敗、撮影を中断")
                break

            # スクリーンショット撮影
            screenshot = pyautogui.screenshot(region=kindle_region)

            # 画像品質向上を適用
            if AUTO_ENHANCE_IMAGES:
                screenshot = enhance_image(screenshot, ENHANCEMENT_LEVEL)
            
            screenshot.save(file_path)
            logger.info(f"ページ {i} を撮影: {os.path.basename(file_path)}")
            
            # OCRでテキスト抽出
            if AUTO_EXTRACT_TEXT:
                extracted_text = extract_text_from_image(screenshot, OCR_LANGUAGE)
                if extracted_text:
                    save_text_to_file(texts_dir, i, extracted_text)
                    print(f"  OCR: {len(extracted_text)}文字を抽出")
            
            # プログレスバーを更新
            progress_bar.update(i, f"ページ {i} 撮影完了")

            # 自動終了検知が有効な場合
            if AUTO_DETECT_END and previous_screenshot is not None:
                similarity = calculate_image_similarity(previous_screenshot, screenshot)
                logger.info(f"ページ {i} 類似度: {similarity:.3f}")
                print(f"  類似度: {similarity:.3f}")
                
                if similarity >= DUPLICATE_THRESHOLD:
                    duplicate_count += 1
                    logger.warning(f"重複検知: {duplicate_count}/{max_duplicates}")
                    print(f"  重複検知: {duplicate_count}/{max_duplicates}")
                    
                    if duplicate_count >= max_duplicates:
                        logger.info(f"自動終了: 同じページが{max_duplicates}回続いたため、処理を終了")
                        print(f"\n【自動終了】同じページが{max_duplicates}回続いたため、処理を終了します。")
                        print(f"最終ページ: {i}")
                        progress_bar.finish(f"自動終了 - 撮影ページ数: {i}")
                        break
                else:
                    duplicate_count = 0  # リセット

            previous_screenshot = screenshot.copy()

            # 最後のページでない場合のみページをめくる
            if i < MAX_PAGES:
                logger.info(f"ページ {i} から {i+1} に送り中...")
                print(f"  ページ送り中...")
                if turn_page():
                    # ページが切り替わるまで待機
                    time.sleep(INTERVAL)
                    logger.info(f"ページ送り完了、{INTERVAL}秒待機")
                    print(f"  待機完了")
                else:
                    logger.error(f"ページ送りに失敗")
                    print(f"  ページ送りに失敗しました")
        
        # ループが正常に完了した場合
        if i == MAX_PAGES:
            progress_bar.finish(f"最大ページ数到達 - 撮影ページ数: {MAX_PAGES}")

    except KeyboardInterrupt:
        logger.warning("ユーザーによって処理が中断されました")
        print("\nユーザーによって処理が中断されました。")
    except pyautogui.FailSafeException:
        logger.warning("緊急停止: マウスが画面左上に移動されたため、処理を停止")
        print("\n【緊急停止】マウスが画面左上に移動されたため、処理を停止しました。")
    except Exception as e:
        logger.error(f"エラーが発生: {e}")
        print(f"\nエラーが発生しました: {e}")
    finally:
        # 重複ファイルのクリーンアップ
        if AUTO_CLEANUP_DUPLICATES and duplicate_count >= max_duplicates:
            cleanup_duplicate_files(session_dir, CLEANUP_DUPLICATE_COUNT)
        
        # PDF変換
        if AUTO_CONVERT_TO_PDF:
            logger.info("PDF変換を開始")
            # セッション名から書籍タイトルを生成
            session_name = os.path.basename(session_dir)
            book_title = f"Kindle_Book_{session_name}"
            pdf_path = convert_to_pdf(session_dir, book_title)
            if pdf_path:
                logger.info(f"PDF変換完了: {pdf_path}")
                print(f"PDFファイル: {pdf_path}")
        
        logger.info("処理を終了")
        print(f"\n処理を終了します。")
        print(f"撮影した画像は {session_dir} に保存されています。")

if __name__ == "__main__":
    main()