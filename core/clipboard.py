import time
import win32clipboard
import win32con
import keyboard


def _get_clipboard_text() -> str:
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
    old_clipboard = _get_clipboard_text()

    try:
        _set_clipboard_text("")
        keyboard.send("ctrl+c")
        # Chờ ngắn, bọc try/except để không bị KeyboardInterrupt làm chết app
        try:
            time.sleep(0.08)
        except KeyboardInterrupt:
            pass
        selected = _get_clipboard_text()
    except Exception as e:
        print(f"[clipboard] Lỗi lấy văn bản: {e}")
        selected = ""
    finally:
        try:
            if old_clipboard:
                _set_clipboard_text(old_clipboard)
            else:
                _set_clipboard_text("")
        except Exception:
            pass

    return selected.strip()