import cv2
import time

# ================================
# 1. RTSP URL — replace with yours
# ================================
rtsp_url = "rtsp://admin:Patan%402020@192.168.0.5:1050/Streaming/Channels/101"

# ================================
# 2. Open RTSP stream
# ================================
print("Opening RTSP stream...")
cap = cv2.VideoCapture(rtsp_url)

if not cap.isOpened():
    print("❌ Failed to open RTSP stream.")
    exit(1)

print("✅ RTSP stream opened successfully. Showing frames...")

# ================================
# 3. Set preview size (to avoid 4K corner zoom issue)
# ================================
DISPLAY_W = 1280
DISPLAY_H = 720

# ================================
# 4. FPS Counter variables
# ================================
frames = 0
last = time.time()
shown_fps = 0.0

# ================================
# 5. Main loop
# ================================
while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Failed to grab frame.")
        break

    height, width = frame.shape[:2]

    # Resize frame to prevent “zoomed corner” when source is 4K
    display = cv2.resize(frame, (DISPLAY_W, DISPLAY_H), interpolation=cv2.INTER_AREA)

    # Calculate FPS
    frames += 1
    now = time.time()
    if now - last >= 1.0:
        shown_fps = frames / (now - last)
        last = now
        frames = 0

    # Overlay FPS info
    cv2.putText(
        display,
        f"Preview ~{shown_fps:.1f} FPS  (source {width}x{height})",
        (10, 24),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (20, 220, 20),
        2,
        cv2.LINE_AA
    )

    # Show window
    cv2.imshow("RTSP Preview", display)

    # Press Q to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ================================
# 6. Cleanup
# ================================
cap.release()
cv2.destroyAllWindows()
print("Stream closed.")
