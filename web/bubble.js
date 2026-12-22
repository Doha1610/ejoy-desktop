document.addEventListener("DOMContentLoaded", () => {
  const closeBtn = document.getElementById("closeBtn");
  const header = document.querySelector(".header");
  const wordText = document.getElementById("wordText");

  // Nhấn vào từ gốc để mở rộng / thu gọn nếu văn bản quá dài
  if (wordText) {
    wordText.addEventListener("click", (e) => {
      e.stopPropagation(); // tránh kích hoạt kéo cửa sổ khi chỉ muốn xem chữ
      wordText.classList.toggle("expanded");
    });
  }

  if (!closeBtn || !header) return;
  if (typeof qt === "undefined" || !qt.webChannelTransport) return;

  new QWebChannel(qt.webChannelTransport, function (channel) {
    const bridge = channel.objects.bridge;

    closeBtn.addEventListener("click", () => {
      if (bridge && bridge.closeBubble) {
        bridge.closeBubble();
      }
    });

    // Kéo cửa sổ (chỉ kéo khi nhấn vào header, không phải vào chữ đang expanded)
    let dragging = false;
    let startX = 0;
    let startY = 0;

    header.addEventListener("mousedown", (e) => {
      if (e.button !== 0) return;
      if (e.target === wordText) return; // nhấn vào chữ để toggle, không kéo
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
    wordEl.classList.remove("expanded"); // reset trạng thái thu gọn mỗi lần có dữ liệu mới
  }
  if (phoneticEl) phoneticEl.textContent = data.phonetic || "";
  if (translationEl) translationEl.textContent = data.translation || "";
};