import cv2
from ultralytics import YOLO

model = YOLO("best.pt")

# Choose one:
# SOURCE = "fire.png"  # Image
# SOURCE = "video.mp4"  # Video
SOURCE = 0             # Webcam

cv2.namedWindow("YOLO Prediction", cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Prediction", 800, 600)
cv2.moveWindow("YOLO Prediction", 300, 100)

results = model.predict(
    source=SOURCE,
    conf=0.25,
    stream=True
)

for result in results:
    image = result.plot()

    cv2.imshow("YOLO Prediction", image)
    if SOURCE == "fire.png":
        cv2.waitKey(0)  # Keep image open until you press a key
        break
    # Press q to close video or webcam
    if cv2.waitKey(1) == ord("q"):
        break

cv2.destroyAllWindows()
