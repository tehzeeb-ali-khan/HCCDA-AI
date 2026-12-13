import cv2
from ultralytics import YOLO

model = YOLO("best.pt")

Source = r"C:\Users\Muhammad Huzifa\Downloads\192687-893427276_medium.mp4"

cv2.namedWindow("YOLO Prediction" ,cv2.WINDOW_NORMAL)
cv2.resizeWindow("YOLO Prediction", 800,600)
cv2.moveWindow("YOLO Prediction", 300,100)

results  = model.predict(
    source = Source ,
    conf = 0.25,
    stream = True 

)

for result in results:
    image = result.plot()

    cv2.imshow("YOLO Prediction" , image)
    if Source == "image.png":
        cv2.waitkey(0)
        break
    if cv2.waitKey(1) == ord("q"):
        break
cv2.destroyAllWindows()