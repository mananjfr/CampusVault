import customtkinter as ctk
from tkinter import messagebox
import multiprocessing
import queue

# Import your existing modules
from modules import passgen
from modules import lostandfound
from modules import face_system 

# --- MODERN APPEARANCE CONFIGURATION ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Design Tokens
COLORS = {
    "bg_main": "#121212",        # Very dark background
    "bg_sidebar": "#1E1E1E",     # Slightly lighter for sidebar
    "bg_card": "#252525",        # Cards
    "bg_card_hover": "#2F2F2F",  # Card hover state
    "primary": "#3B8ED0",        # Blue
    "success": "#2CC985",        # Green
    "danger": "#E04F5F",         # Red
    "text_main": "#FFFFFF",
    "text_sub": "#A1A1AA"
}

class MainDashboard(ctk.CTk):
    def __init__(self):
        super().__init__()

        # State
        self.current_user = None
        self.login_queue = multiprocessing.Queue()

        # Window Setup
        self.title("Smart Campus System")
        self.geometry("1100x700")
        self.configure(fg_color=COLORS["bg_main"])
        
        # Grid Configuration (1 row, 2 cols: Sidebar, Main)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=COLORS["bg_sidebar"])
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        # App Logo/Title
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="🎓 SmartCampus", 
                                      font=ctk.CTkFont(family="Roboto", size=24, weight="bold"),
                                      text_color=COLORS["text_main"])
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 10))
        
        self.version_label = ctk.CTkLabel(self.sidebar_frame, text="v2.1 Integrated", 
                                         font=ctk.CTkFont(family="Roboto", size=12),
                                         text_color=COLORS["text_sub"])
        self.version_label.grid(row=1, column=0, padx=20, pady=(0, 30))

        # Sidebar Buttons
        self.sidebar_btn_1 = self.create_sidebar_button("📊 Dashboard", 2, outline=True)
        self.sidebar_btn_2 = self.create_sidebar_button("⚙️ Settings", 3)
        
        self.exit_btn = ctk.CTkButton(self.sidebar_frame, text="Exit System",
                                     fg_color="transparent", border_width=1, 
                                     border_color=COLORS["danger"], text_color=COLORS["danger"],
                                     hover_color="#331010", command=self.quit)
        self.exit_btn.grid(row=5, column=0, padx=20, pady=20, sticky="ew")

        # --- MAIN CONTENT ---
        self.main_view = ctk.CTkFrame(self, fg_color="transparent")
        self.main_view.grid(row=0, column=1, sticky="nsew", padx=30, pady=30)
        
        # Dashboard Header
        self.create_header(self.main_view)
        
        # System Status
        self.create_system_status(self.main_view)
        
        # Action Grid
        self.create_action_grid(self.main_view)

    def create_sidebar_button(self, text, row, outline=False):
        btn = ctk.CTkButton(self.sidebar_frame, text=text, height=40, anchor="w",
                           fg_color=COLORS["bg_card"] if outline else "transparent",
                           text_color=COLORS["text_main"], hover_color=COLORS["bg_card_hover"],
                           font=ctk.CTkFont(size=14))
        btn.grid(row=row, column=0, padx=20, pady=5, sticky="ew")
        return btn

    def create_header(self, parent):
        self.header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(self.header_frame, text="Overview", 
                            font=ctk.CTkFont(family="Roboto", size=32, weight="bold"))
        title.pack(side="left")
        
        self.user_badge = ctk.CTkLabel(self.header_frame, text="� Guest User", 
                                      font=ctk.CTkFont(size=14), text_color=COLORS["text_sub"])
        self.user_badge.pack(side="right")

    def update_header_user(self):
        if self.current_user:
            self.user_badge.configure(text=f"👤 {self.current_user}", text_color=COLORS["primary"])
        else:
            self.user_badge.configure(text="🔒 Guest User", text_color=COLORS["text_sub"])

    def create_system_status(self, parent):
        status_frame = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], height=80, corner_radius=12)
        status_frame.pack(fill="x", pady=(0, 30))
        status_frame.pack_propagate(False)
        
        content = ctk.CTkFrame(status_frame, fg_color="transparent")
        content.pack(expand=True, fill="x", padx=20)
        
        self.status_indicator = ctk.CTkLabel(content, text="●", font=ctk.CTkFont(size=24), text_color=COLORS["danger"])
        self.status_indicator.pack(side="left", padx=(0, 10))
        
        self.status_text = ctk.CTkLabel(content, text="Authentication Required", 
                                       font=ctk.CTkFont(size=18, weight="bold"))
        self.status_text.pack(side="left")
        
        sub = ctk.CTkLabel(content, text="Use Face Security to login", 
                          font=ctk.CTkFont(size=13), text_color=COLORS["text_sub"])
        sub.pack(side="right")

    def create_action_grid(self, parent):
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure((0, 1, 2), weight=1)
        grid.grid_rowconfigure(0, weight=1)

        # Card 1: Lost & Found
        self.create_feature_card(
            grid, 0, 0,
            "📂", "Lost & Found", "Report items (Login Rec.)",
            COLORS["success"], self.open_lf
        )
        
        # Card 2: Token Generator
        self.create_feature_card(
            grid, 0, 1,
            "🔑", "Secure Token", "Generate access tokens",
            COLORS["primary"], self.open_pass
        )
        
        # Card 3: Face Security (Login)
        self.create_feature_card(
            grid, 0, 2,
            "👁️", "Face Login", "Authenticate via Camera",
            COLORS["danger"], self.login_flow
        )

    def create_feature_card(self, parent, row, col, icon, title, desc, accent, cmd):
        container = ctk.CTkFrame(parent, fg_color=COLORS["bg_card"], corner_radius=16)
        container.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        
        def on_enter(e): container.configure(fg_color=COLORS["bg_card_hover"])
        def on_leave(e): container.configure(fg_color=COLORS["bg_card"])
        def on_click(e): cmd()
        
        for w in [container]:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", on_click)

        inner = ctk.CTkFrame(container, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")
        
        icon_lbl = ctk.CTkLabel(inner, text=icon, font=ctk.CTkFont(size=48))
        icon_lbl.pack(pady=(0, 15))
        
        title_lbl = ctk.CTkLabel(inner, text=title, font=ctk.CTkFont(size=20, weight="bold"))
        title_lbl.pack()
        
        desc_lbl = ctk.CTkLabel(inner, text=desc, font=ctk.CTkFont(size=13), text_color=COLORS["text_sub"])
        desc_lbl.pack(pady=(5, 0))
        
        line = ctk.CTkFrame(container, height=4, fg_color=accent, corner_radius=0)
        line.place(relx=0, rely=1, anchor="sw", relwidth=1)
        
        for child in [inner, icon_lbl, title_lbl, desc_lbl]:
            child.bind("<Button-1>", on_click)
            child.bind("<Enter>", on_enter)
            child.bind("<Leave>", on_leave)

    def login_flow(self):
        if self.current_user:
            if messagebox.askyesno("Logout", f"Logged in as {self.current_user}.\nLogout?"):
                self.current_user = None
                self.update_header_user()
                self.status_text.configure(text="Authentication Required")
                self.status_indicator.configure(text_color=COLORS["danger"])
            return

        # Start Camera Process
        face_system.attempt_login(self.login_queue)
        self.check_login_queue()

    def check_login_queue(self):
        try:
            msg = self.login_queue.get_nowait()
            # Handle messages
            status, data = msg
            
            if status == "MATCH":
                self.current_user = data
                self.update_header_user()
                messagebox.showinfo("Login Success", f"Welcome back, {data}!")
                
                # Update System Status
                self.status_text.configure(text=f"Active Session: {data}")
                self.status_indicator.configure(text_color=COLORS["success"])
                
            elif status == "TIMEOUT":
                messagebox.showwarning("Login Failed", "No face recognized within timeout.")
            elif status == "ERROR":
                messagebox.showerror("System Error", f"Face System: {data}")
            elif status == "CANCEL":
                pass # User closed window
                
        except queue.Empty:
            # Poll again in 100ms
            self.after(100, self.check_login_queue)

    def open_lf(self):
        if not self.current_user:
            messagebox.showwarning("Access Denied", "Please login with Face Security to access the Cloud Portal.")
            self.login_flow()
            return
        lostandfound.run_lost_and_found(self.current_user)

    def open_pass(self):
        if self.current_user:
            # Auto-generate
            pwd = passgen.generate_password(self.current_user, length=14)
            messagebox.showinfo("Secure Token", f"Token for {self.current_user}:\n\n{pwd}")
        else:
            # Guest Mode
            dialog = ctk.CTkInputDialog(text="Login recommended.\nEnter Guest Name:", title="Guest Token")
            name = dialog.get_input()
            if name:
                pwd = passgen.generate_password(name, length=12)
                messagebox.showinfo("Guest Token", f"Token:\n\n{pwd}")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    app = MainDashboard()
    app.mainloop()