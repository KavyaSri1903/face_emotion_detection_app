import cv2
from fer import FER
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import datetime
import os


class FaceEmotionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Face Emotion Detection - Live | Image | Video")
        self.root.geometry("900x900")
        self.root.resizable(False, False)
        self.root.state('zoomed')


        # ===== Load Background Image =====
        try:
            bg_img = Image.open("background.png")
            bg_img = bg_img.resize((1500, 900))  # match window size
            self.bg_photo = ImageTk.PhotoImage(bg_img)
            bg_label = tk.Label(root, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception as e:
            print("Error loading background image:", e)
            root.configure(bg="#e6f0ff")  # fallback background color
        # ===== Top Frame for Logo + Title =====
        top_frame = tk.Frame(root, bg="#e6f0ff")
        top_frame.place(x=10, y=10)  # position near top-left
        # ===== Load Logo =====
        try:
            logo_img = Image.open("logo.png")
            logo_img = logo_img.resize((80, 80))  # adjust size if needed
            self.logo_photo = ImageTk.PhotoImage(logo_img)
            logo_label = tk.Label(top_frame, image=self.logo_photo, bg="#e6f0ff")
            logo_label.pack(side="left", padx=5)
        except Exception as e:
            print("Error loading logo:", e)

        # ===== Add Title Beside Logo =====
        title_label = tk.Label(top_frame, text="😳 Face Emotion Detection",
                            font=("Arial", 24, "bold"), fg="#003366")
        title_label.pack(side="left", padx=20, pady=20)
        # ===== Variables =====
        self.cap = None
        self.running = False
        self.detector = FER(mtcnn=True)

        # ===== Style =====
        style = ttk.Style()
        style.configure("TFrame", background="#e6f0ff")
        style.configure("TButton", font=("Arial", 11, "bold"), padding=5)
        style.configure("TLabel", background="#e6f0ff")

        # ===== Menu Bar =====
        menubar = tk.Menu(root, bg="#cce0ff", tearoff=0)
        file_menu = tk.Menu(menubar, tearoff=0, bg="#cce0ff")
        file_menu.add_command(label="Quit", command=self.quit_app)
        menubar.add_cascade(label="File", menu=file_menu)
        help_menu = tk.Menu(menubar, tearoff=0, bg="#cce0ff")
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        root.config(menu=menubar)

        # ===== Main Frame =====
        main_frame = ttk.Frame(root, padding=10)
        main_frame.place(relx=0.5, rely=0.5, anchor="center")  # place frame on top of bg

        # ===== Widgets =====
        title_label = ttk.Label(main_frame, text="Check Your Facial Expression Here!!!",
                                font=("Arial", 20, "bold"), background="#99ccff")
        title_label.grid(row=0, column=0, columnspan=5, pady=10, sticky="ew")

        self.video_label = ttk.Label(main_frame)
        self.video_label.grid(row=1, column=0, columnspan=5, pady=10)

        self.emotion_var = tk.StringVar(value="Detected Emotion: None")
        self.emotion_label = ttk.Label(main_frame, textvariable=self.emotion_var,
                                       font=("Arial", 14, "bold"))
        self.emotion_label.grid(row=2, column=0, columnspan=5, pady=10)

        ttk.Button(main_frame, text="Start Camera", command=self.start_camera).grid(row=3, column=0, padx=5, pady=5)
        ttk.Button(main_frame, text="Stop Camera", command=self.stop_camera).grid(row=3, column=1, padx=5, pady=5)
        ttk.Button(main_frame, text="Capture Snapshot", command=self.capture_snapshot).grid(row=3, column=2, padx=5, pady=5)
        ttk.Button(main_frame, text="Detect From Image", command=self.detect_from_image).grid(row=3, column=3, padx=5, pady=5)
        ttk.Button(main_frame, text="Detect From Video", command=self.detect_from_video).grid(row=3, column=4, padx=5, pady=5)
        ttk.Button(main_frame, text="Quit", command=self.quit_app).grid(row=4, column=2, padx=5, pady=10)

        

    def start_camera(self):
        if self.running:
            return
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Error", "Cannot access camera.")
            return
        self.running = True
        threading.Thread(target=self.update_frame, daemon=True).start()

    def stop_camera(self):
        self.running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_label.config(image='')

    def capture_snapshot(self):
        if not self.running or self.cap is None:
            messagebox.showwarning("Warning", "Camera not running.")
            return
        ret, frame = self.cap.read()
        if ret:
            emotion = self.emotion_var.get().split(": ")[1]
            fname = f"snapshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{emotion}.jpg"
            cv2.imwrite(fname, frame)
            messagebox.showinfo("Saved", f"Snapshot saved as {fname}")

    def detect_from_image(self):
        file_path = filedialog.askopenfilename(title="Select Image",
                                               filetypes=[("Image files", "*.jpg *.jpeg *.png")])
        if not file_path:
            return
        img = cv2.imread(file_path)
        if img is None:
            messagebox.showerror("Error", "Cannot read image.")
            return
        result = self.detector.detect_emotions(img)
        emotion_text = "None"
        for r in result:
            (x, y, w, h) = r["box"]
            emotions = r["emotions"]
            top_emotion = max(emotions, key=emotions.get)
            emotion_text = top_emotion
            cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(img, top_emotion, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        self.show_image(img)
        self.emotion_var.set(f"Detected Emotion: {emotion_text}")
    
    def detect_from_video(self):
        file_path = filedialog.askopenfilename(title="Select Video",
                                               filetypes=[("Video files", "*.mp4 *.avi *.mov")])
        if not file_path:
            return
        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            messagebox.showerror("Error", "Cannot open video.")
            return
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            frame = cv2.resize(frame, (640, 480))
            result = self.detector.detect_emotions(frame)
            for r in result:
                (x, y, w, h) = r["box"]
                emotions = r["emotions"]
                top_emotion = max(emotions, key=emotions.get)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, top_emotion, (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.imshow("Video Emotion Detection", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        cap.release()
        cv2.destroyAllWindows()

    def quit_app(self):
        self.stop_camera()
        self.root.destroy()

    def show_about(self):
        messagebox.showinfo("About", "Face Emotion Detection App\nLive camera, image, and video detection.\nBuilt with Tkinter, OpenCV, and FER.") 
    def update_frame(self):
        while self.running and self.cap:
            ret, frame = self.cap.read()
            if not ret:
                break
            frame = cv2.flip(frame, 1)
            result = self.detector.detect_emotions(frame)
            emotion_text = "None"
            for r in result:
                (x, y, w, h) = r["box"]
                emotions = r["emotions"]
                top_emotion = max(emotions, key=emotions.get)
                emotion_text = top_emotion
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, top_emotion, (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            self.emotion_var.set(f"Detected Emotion: {emotion_text}")
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(img)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.config(image=imgtk)
        self.stop_camera()

    def show_image(self, cv_img):
        img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (640, 480))
        img = Image.fromarray(img)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.config(image=imgtk)

if __name__ == "__main__":
    root = tk.Tk()
    app = FaceEmotionApp(root)
    root.mainloop()
