import pyautogui
import time
import os
from datetime import datetime
from PIL import Image
import numpy as np

# ===== 設定項目 =====
AUTO_DETECT_END = True  # 自動終了検知を有効にする
MAX_PAGES = 1000  # 最大ページ数（安全装置）
INTERVAL = 1.5   # ページめくり後の待機時間（秒）
OUTPUT_DIR = os.path.expanduser("~/Downloads/Kindle_Python_Shots") # 保存先
FAILSAFE = True  # マウスを画面左上に移動すると緊急停止
DUPLICATE_THRESHOLD = 0.98  # 重複検知の閾値（98%以上同じなら終了）

# クリーンアップ設定
AUTO_CLEANUP_DUPLICATES = True  # 重複ファイルを自動削除
CLEANUP_DUPLICATE_COUNT = 5  # 削除する重複ファイル数（最後のN枚を削除）

# ディスプレイ・ウィンドウ設定
TARGET_DISPLAY = None  # None=全画面, 0=メインディスプレイ, 1=サブディスプレイ
TARGET_WINDOW = "Kindle"   # None=全画面, "Kindle"=Kindleウィンドウのみ
WINDOW_REGION = (1920, 37, 1512, 945)   # 手動で座標指定する場合 (x, y, width, height)
AUTO_FOCUS_KINDLE = True  # Kindleウィンドウを自動で最前面に移動
AUTO_MOVE_MOUSE = True  # マウスカーソルをKindleウィンドウに移動
PAGE_TURN_METHOD = "keyboard"  # "keyboard"=キーボード, "click"=クリック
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
        
        # セッションディレクトリ内の画像ファイルを取得
        image_files = [f for f in os.listdir(session_dir) if f.endswith('.png')]
        image_files.sort()  # ファイル名順でソート
        
        if len(image_files) <= duplicate_count:
            print(f"警告: 削除対象のファイル数({len(image_files)})が削除予定数({duplicate_count})以下です。")
            return
        
        # 最後のN枚を削除
        files_to_delete = image_files[-duplicate_count:]
        deleted_count = 0
        
        print(f"\n【クリーンアップ】重複ファイルを削除します...")
        for file_name in files_to_delete:
            file_path = os.path.join(session_dir, file_name)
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
            tell application "Kindle"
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
                click_x = x + width - 50  # 右端から50px内側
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

def get_target_region():
    """
    撮影対象の領域を取得する関数
    """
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
    print(">>> Kindleスクリーンショット自動化スクリプト <<<")
    
    # PyAutoGUIの設定
    pyautogui.FAILSAFE = FAILSAFE
    if FAILSAFE:
        print("【安全機能】マウスを画面左上に移動すると緊急停止します。")

    # ディスプレイ・ウィンドウ情報を表示
    get_display_info()
    get_window_info()
    
    # 撮影対象の領域を取得
    target_region = get_target_region()

    # 保存先フォルダを作成（タイムスタンプ付き）
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_dir = os.path.join(OUTPUT_DIR, f"session_{timestamp}")
    os.makedirs(session_dir, exist_ok=True)
    print(f"画像を {session_dir} に保存します。")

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

    try:
        # 撮影領域を使用
        kindle_region = target_region

        previous_screenshot = None

        for i in range(1, MAX_PAGES + 1):
            # ゼロ埋めしたファイルパスを生成
            file_path = os.path.join(session_dir, f"page_{i:04d}.png")

            # スクリーンショット撮影
            screenshot = pyautogui.screenshot(region=kindle_region)
            screenshot.save(file_path)
            print(f"ページ {i} を撮影しました: {os.path.basename(file_path)}")

            # 自動終了検知が有効な場合
            if AUTO_DETECT_END and previous_screenshot is not None:
                similarity = calculate_image_similarity(previous_screenshot, screenshot)
                print(f"  類似度: {similarity:.3f}")
                
                if similarity >= DUPLICATE_THRESHOLD:
                    duplicate_count += 1
                    print(f"  重複検知: {duplicate_count}/{max_duplicates}")
                    
                    if duplicate_count >= max_duplicates:
                        print(f"\n【自動終了】同じページが{max_duplicates}回続いたため、処理を終了します。")
                        print(f"最終ページ: {i}")
                        break
                else:
                    duplicate_count = 0  # リセット

            previous_screenshot = screenshot.copy()

            # 最後のページでない場合のみページをめくる
            if i < MAX_PAGES:
                print(f"  ページ送り中...")
                if turn_page():
                    # ページが切り替わるまで待機
                    time.sleep(INTERVAL)
                    print(f"  待機完了")
                else:
                    print(f"  ページ送りに失敗しました")

    except KeyboardInterrupt:
        print("\nユーザーによって処理が中断されました。")
    except pyautogui.FailSafeException:
        print("\n【緊急停止】マウスが画面左上に移動されたため、処理を停止しました。")
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
    finally:
        # 重複ファイルのクリーンアップ
        if AUTO_CLEANUP_DUPLICATES and duplicate_count >= max_duplicates:
            cleanup_duplicate_files(session_dir, CLEANUP_DUPLICATE_COUNT)
        
        print(f"\n処理を終了します。")
        print(f"撮影した画像は {session_dir} に保存されています。")

if __name__ == "__main__":
    main()