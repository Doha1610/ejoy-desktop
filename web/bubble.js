document.addEventListener("DOMContentLoaded", () => {
  const closeBtn = document.getElementById("closeBtn");
  const wordText = document.getElementById("wordText");
  const bubble = document.querySelector(".bubble");

  // Nhấn vào từ gốc để mở rộng / thu gọn nếu văn bản quá dài
  if (wordText) {
    wordText.addEventListener("click", (e) => {
      e.stopPropagation();
      wordText.classList.toggle("expanded");
    });
  }

  if (!closeBtn || !bubble) return;
  if (typeof qt === "undefined" || !qt.webChannelTransport) return;

  new QWebChannel(qt.webChannelTransport, function (channel) {
    const bridge = channel.objects.bridge;

    closeBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      if (bridge && bridge.closeBubble) {
        bridge.closeBubble();
      }
    });

    let dragging = false;
    let startX = 0;
    let startY = 0;

    bubble.addEventListener("mousedown", (e) => {
      if (e.button !== 0) return;

      // Không kéo nếu click vào nút, hoặc đang bôi đen chữ trong nội dung
      if (
        e.target.closest("button") ||
        e.target === wordText ||
        window.getSelection().toString().length > 0
      ) {
        return;
      }

      dragging = true;
      startX = e.screenX;
      startY = e.screenY;
      if (bridge && bridge.startDrag) {
        bridge.startDrag();
      }
    });

    window.addEventListener("mousemove", (e) => {
      if (!dragging) return;
      const dx = e.screenX - startX;
      const dy = e.screenY - startY;
      startX = e.screenX;
      startY = e.screenY;
      if (bridge && bridge.dragMove) {
        bridge.dragMove(dx, dy);
      }
    });

    window.addEventListener("mouseup", () => {
      dragging = false;
    });
  });
});

// Hàm toàn cục để Python gọi qua runJavaScript
window.updateBubbleData = function (data) {
  const wordEl = document.getElementById("wordText");
  const phoneticEl = document.getElementById("phoneticText");
  const translationEl = document.getElementById("translationText");

  if (wordEl) {
    wordEl.textContent = data.word || "";
    wordEl.classList.remove("expanded");
  }
  if (phoneticEl) phoneticEl.textContent = data.phonetic || "";
  if (translationEl) translationEl.textContent = data.translation || "";
};