import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import firebase_admin
from firebase_admin import credentials, firestore
from modules import passgen

# --- FIREBASE SETUP ---
if not firebase_admin._apps:
    try:
        cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
    except Exception as e:
        print(f"FIREBASE ERROR: {e}")

# Design Tokens (Matching Main)
COLORS = {
    "bg_main": "#121212",
    "bg_content": "#1E1E1E",
    "bg_card": "#252525",
    "bg_input": "#2F2F2F",
    "primary": "#3B8ED0",
    "primary_hover": "#2C6B9E",
    "success": "#2CC985",
    "danger": "#E04F5F",
    "text_main": "#FFFFFF",
    "text_sub": "#A1A1AA",
    "border": "#404040"
}

class LostAndFoundApp(ctk.CTkToplevel):
    def __init__(self, user=None):
        super().__init__()
        
        self.user = user
        self.title("Cloud Portal - Lost & Found")
        self.geometry("1000x800")
        self.configure(fg_color=COLORS["bg_main"])
        
        # Connect DB
        try:
            self.db = firestore.client()
        except:
            messagebox.showerror("Error", "No Database Connection")
            self.destroy()
            return

        # Layout: Grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.create_header()

        # --- TABS ---
        self.tabview = ctk.CTkTabview(self, 
                                     fg_color=COLORS["bg_content"],
                                     segmented_button_fg_color=COLORS["bg_card"],
                                     segmented_button_selected_color=COLORS["primary"],
                                     segmented_button_selected_hover_color=COLORS["primary_hover"],
                                     segmented_button_unselected_color=COLORS["bg_card"],
                                     segmented_button_unselected_hover_color=COLORS["bg_input"],
                                     text_color=COLORS["text_main"],
                                     corner_radius=12)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 30))
        
        self.tabview.add("📝 Report Item")
        self.tabview.add("🌐 Global Feed")
        
        # Setup the two screens
        print("DEBUG: Setting up Report Tab...")
        self.setup_report_tab()
        print("DEBUG: Setting up Feed Tab...")
        self.setup_feed_tab()
        print("DEBUG: Init Complete.")

    def create_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=30)
        
        title_text = f"Welcome, {self.user}" if self.user else "Lost & Found Portal"
        title = ctk.CTkLabel(header, text=title_text, 
                            font=ctk.CTkFont(family="Roboto", size=32, weight="bold"),
                            text_color=COLORS["text_main"])
        title.pack(anchor="w")
        
        sub_text = "Verified Cloud Connection" if self.user else "Global Cloud Database"
        sub = ctk.CTkLabel(header, text=f"{sub_text} • Real-time Sync", 
                          font=ctk.CTkFont(family="Roboto", size=14),
                          text_color=COLORS["text_sub"])
        sub.pack(anchor="w")

    def setup_report_tab(self):
        tab = self.tabview.tab("📝 Report Item")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1) # Ensure scroll frame expands
        
        # Make the form scrollable to prevent clipping
        scroll_container = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        scroll_container.grid(row=0, column=0, sticky="nsew")
        scroll_container.grid_columnconfigure(0, weight=1)

        # Central Form Container
        form = ctk.CTkFrame(scroll_container, fg_color="transparent")
        form.pack(pady=20, padx=20)
        
        # Title
        ctk.CTkLabel(form, text="Submit New Report", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color=COLORS["text_main"]).pack(pady=(0, 30))
        
        # Input Fields
        self.cat_var = self.create_dropdown(form, "Category", 
            ["Electronics", "Keys", "Wallet", "ID Card", "Clothing", "Books", "Other"])
            
        self.loc_entry = self.create_input(form, "Location Found", "e.g. Library, 2nd Floor")
        self.contact_entry = self.create_input(form, "Contact Info", "Email or Phone")
        
        if self.user:
            self.contact_entry.insert(0, self.user)
            # User requested this to be editable
            self.contact_entry.configure(state="normal", fg_color=COLORS["bg_input"], text_color=COLORS["text_main"])
        
        # Token Generator
        self.create_label(form, "Claim Token (Auto-generated)")
        token_frame = ctk.CTkFrame(form, fg_color="transparent")
        token_frame.pack(pady=(5, 25), fill="x", expand=True)
        
        self.token_entry = ctk.CTkEntry(token_frame, width=280, height=45, corner_radius=8,
                                       fg_color=COLORS["bg_input"], border_color=COLORS["border"],
                                       text_color=COLORS["text_main"])
        self.token_entry.pack(side="left", padx=(0, 10))
        
        # Enhanced Generate Button
        ctk.CTkButton(token_frame, text="🎲 Generate", width=110, height=45,
                     fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
                     corner_radius=8, font=ctk.CTkFont(weight="bold"),
                     command=self.generate_token).pack(side="left")

        # Auto-generate if user
        if self.user:
            self.generate_token()

        # Submit Button - Enhanced Visibility
        submit_btn = ctk.CTkButton(form, text="☁️   Upload Report to Cloud", width=400, height=55,
                     fg_color=COLORS["success"], hover_color="#229A65",
                     font=ctk.CTkFont(size=18, weight="bold"),
                     corner_radius=12,
                     command=self.upload)
        submit_btn.pack(pady=(20, 40)) # Extra padding at bottom

    def create_label(self, parent, text):
        ctk.CTkLabel(parent, text=text, text_color=COLORS["text_sub"],
                    font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(fill="x", pady=(0, 5))

    def create_input(self, parent, label, placeholder):
        self.create_label(parent, label)
        entry = ctk.CTkEntry(parent, width=400, height=45, corner_radius=8,
                            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
                            text_color=COLORS["text_main"], placeholder_text=placeholder)
        entry.pack(pady=(0, 20))
        return entry

    def create_dropdown(self, parent, label, values):
        self.create_label(parent, label)
        combo = ctk.CTkComboBox(parent, values=values, width=400, height=45, corner_radius=8,
                               fg_color=COLORS["bg_input"], border_color=COLORS["border"],
                               button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
                               dropdown_fg_color=COLORS["bg_card"], text_color=COLORS["text_main"])
        combo.pack(pady=(0, 20))
        combo.set("Select Category")
        return combo

    def setup_feed_tab(self):
        try:
            print("DEBUG: Inside setup_feed_tab")
            tab_name = "🌐 Global Feed"
            tab = self.tabview.tab(tab_name)
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(1, weight=1)
            
            # Tools Bar
            tools = ctk.CTkFrame(tab, fg_color="transparent")
            tools.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
            
            ctk.CTkLabel(tools, text="Recent Reports", 
                        font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
            
            ctk.CTkButton(tools, text="🔄 Refresh Feed", width=120, height=35,
                        fg_color=COLORS["bg_card"], hover_color=COLORS["bg_card_hover"],
                        command=self.load_feed).pack(side="right")
            
            # Scrollable Feed
            self.scroll_frame = ctk.CTkScrollableFrame(tab, fg_color="transparent")
            self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
            
            self.load_feed()
        except Exception as e:
            print(f"ERROR in setup_feed_tab: {e}")
            import traceback
            traceback.print_exc()

    def generate_token(self):
        t_user = self.user if self.user else "ITEM"
        token = passgen.generate_password(t_user, length=10, use_symbols=False)
        self.token_entry.delete(0, tk.END)
        self.token_entry.insert(0, token)

    def upload(self):
        data = {
            "category": self.cat_var.get(),
            "location": self.loc_entry.get(),
            "contact": self.contact_entry.get(),
            "token": self.token_entry.get()
        }
        
        if data["category"] == "Select Category" or not data["token"]:
            messagebox.showwarning("Incomplete", "Category and Token are required.")
            return
            
        if not data["location"] or not data["contact"]:
            messagebox.showwarning("Incomplete", "Please fill all fields.")
            return

        try:
            self.db.collection('lost_items').add(data)
            messagebox.showinfo("Success", "✅ Item uploaded to Google Cloud!")
            # Reset
            self.cat_var.set("Select Category")
            self.loc_entry.delete(0, tk.END)
            if not self.user:
                self.contact_entry.delete(0, tk.END)
            self.token_entry.delete(0, tk.END)
            if self.user:
                self.generate_token()
                
            self.load_feed()
        except Exception as e:
            messagebox.showerror("Error", f"Upload failed: {str(e)}")

    def load_feed(self):
        print("DEBUG: load_feed called")
        if not hasattr(self, 'scroll_frame') or not self.scroll_frame:
            print("WARNING: scroll_frame not initialized.")
            return

        # Clear existing
        for widget in self.scroll_frame.winfo_children(): widget.destroy()

        try:
            print("DEBUG: Fetching from Firestore...")
            docs = self.db.collection('lost_items').stream()
            items = [d.to_dict() for d in docs]
            print(f"DEBUG: Found {len(items)} items")
            
            if not items:
                print("DEBUG: No items found. Showing placeholder.")
                ctk.CTkLabel(self.scroll_frame, text="📭 No items reported recently.",
                            font=ctk.CTkFont(size=16), text_color=COLORS["text_sub"]).pack(pady=50)
                return

            for i, item in enumerate(items):
                print(f"DEBUG: Creating card for item {i}")
                self.create_item_card(item)
            
            print("DEBUG: Feed loaded successfully")
                
        except Exception as e:
            print(f"ERROR in load_feed: {e}")
            import traceback
            traceback.print_exc()
            ctk.CTkLabel(self.scroll_frame, text=f"⚠️ Connection Error: {e}",
                        text_color=COLORS["danger"]).pack(pady=20)

    def create_item_card(self, data):
        card = ctk.CTkFrame(self.scroll_frame, fg_color=COLORS["bg_card"], corner_radius=12)
        card.pack(fill="x", padx=10, pady=8)
        
        # Inner Padding
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=20, pady=15, fill="x")
        
        # Header Row
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x", pady=(0, 10))
        
        icon_map = {"Electronics": "📱", "Keys": "🔑", "Wallet": "👛", "ID Card": "🪪", 
                   "Clothing": "👕", "Books": "📚", "Other": "📦"}
        icon = icon_map.get(data.get('category'), "📦")
        
        ctk.CTkLabel(header, text=f"{icon}  {data.get('category', 'Unknown')}", 
                    font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["text_main"]).pack(side="left")
                    
        # Token Badge
        badge = ctk.CTkFrame(header, fg_color=COLORS["bg_input"], corner_radius=6)
        badge.pack(side="right")
        ctk.CTkLabel(badge, text=f"ID: {data.get('token', 'N/A')}", 
                    font=ctk.CTkFont(family="Roboto Mono", size=12), 
                    text_color=COLORS["primary"]).pack(padx=10, pady=4)
        
        # Details
        self.create_detail_row(inner, "📍", data.get('location', '--'))
        self.create_detail_row(inner, "📞", data.get('contact', '--'))


    def create_detail_row(self, parent, icon, text):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=2)
        ctk.CTkLabel(row, text=icon, width=30).pack(side="left")
        ctk.CTkLabel(row, text=text, text_color=COLORS["text_sub"]).pack(side="left")

def run_lost_and_found(user=None):
    app = LostAndFoundApp(user)
    app.mainloop()