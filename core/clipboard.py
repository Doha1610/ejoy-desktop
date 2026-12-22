import time
import win32clipboard
import win32con
import keyboard


def _get_clipboard_text() -> str:
    """Đọc văn bản hiện tại trong clipboard (nếu có)."""
    try:
        win32clipboard.OpenClipboard()
        if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
            data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
            return data or ""
        return ""
    except Exception:
        return ""
    finally:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass


def _set_clipboard_text(text: str):
    """Ghi văn bản vào clipboard."""
    try:
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardText(text, win32con.CF_UNICODETEXT)
    except Exception as e:
        print(f"[clipboard] Lỗi ghi clipboard: {e}")
    finally:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass


def get_selected_text() -> str:
    """
    Lấy văn bản đang được bôi đen ở bất kỳ ứng dụng nào.
    Cách làm:
      1. Lưu clipboard cũ.
      2. Xóa clipboard (hoặc ghi dấu hiệu) để tránh nhầm với dữ liệu cũ.
      3. Mô phỏng Ctrl+C.
      4. Chờ 50-100ms cho ứng dụng đích copy.
      5. Đọc clipboard mới.
      6. Khôi phục clipboard cũ.
    """
    old_clipboard = _get_clipboard_text()

    # Xóa tạm clipboard để biết Ctrl+C có tạo dữ liệu mới hay không
    _set_clipboard_text("")

    # Mô phỏng Ctrl+C
    keyboard.send("ctrl+c")

    # Chờ một chút để ứng dụng đích kịp ghi vào clipboard
    time.sleep(0.08)

    selected = _get_clipboard_text()

    # Khôi phục clipboard cũ
    if old_clipboard:
        _set_clipboard_text(old_clipboard)
    else:
        _set_clipboard_text("")

    return selected.strip()