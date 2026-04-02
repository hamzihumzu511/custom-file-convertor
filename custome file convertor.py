import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
import threading
import time

# Futuristic color scheme
BG_COLOR = "#0a0e27"
PRIMARY_COLOR = "#00d9ff"
SECONDARY_COLOR = "#ff006e"
ACCENT_COLOR = "#8338ec"
TEXT_COLOR = "#ffffff"
DARK_ACCENT = "#1a1f3a"

class AnimatedButton(tk.Canvas):
    """Custom button with futuristic animations"""
    def __init__(self, parent, text, command, width=250, height=50, **kwargs):
        super().__init__(parent, width=width, height=height, bg=BG_COLOR, 
                         highlightthickness=0, relief=tk.FLAT)
        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.parent = parent
        self.is_selected = False
        self.glow_level = 0
        self.direction = 1
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        
        self.draw_button()
        self.animate_glow()
    
    def draw_button(self):
        self.delete("all")
        # Draw border with glow effect
        glow_color = self.interpolate_color(PRIMARY_COLOR, ACCENT_COLOR, self.glow_level / 100)
        self.create_rectangle(5, 5, self.width-5, self.height-5, 
                             outline=glow_color, width=2)
        # Draw inner rectangle
        self.create_rectangle(7, 7, self.width-7, self.height-7, 
                             outline=PRIMARY_COLOR, width=1, fill=DARK_ACCENT)
        # Draw text
        self.create_text(self.width/2, self.height/2, text=self.text, 
                        fill=PRIMARY_COLOR, font=("Arial", 12, "bold"))
    
    def interpolate_color(self, color1, color2, factor):
        """Interpolate between two hex colors"""
        r1, g1, b1 = int(color1[1:3], 16), int(color1[3:5], 16), int(color1[5:7], 16)
        r2, g2, b2 = int(color2[1:3], 16), int(color2[3:5], 16), int(color2[5:7], 16)
        r = int(r1 + (r2 - r1) * factor)
        g = int(g1 + (g2 - g1) * factor)
        b = int(b1 + (b2 - b1) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def animate_glow(self):
        self.glow_level += self.direction * 2
        if self.glow_level >= 100 or self.glow_level <= 0:
            self.direction *= -1
        self.draw_button()
        self.parent.after(50, self.animate_glow)
    
    def on_enter(self, event):
        self.create_rectangle(0, 0, self.width, self.height, 
                             outline="", fill=ACCENT_COLOR, stipple="gray50")
        self.draw_button()
    
    def on_leave(self, event):
        self.draw_button()
    
    def on_click(self, event):
        self.command()

class LoadingBar(tk.Canvas):
    """Animated loading bar"""
    def __init__(self, parent, width=300, height=20, **kwargs):
        super().__init__(parent, width=width, height=height, bg=BG_COLOR, 
                         highlightthickness=0, relief=tk.FLAT)
        self.width = width
        self.height = height
        self.progress = 0
        self.is_animating = False
    
    def start_animation(self):
        self.is_animating = True
        self.progress = 0
        self.animate()
    
    def animate(self):
        if not self.is_animating:
            return
        
        self.delete("all")
        # Background
        self.create_rectangle(0, 0, self.width, self.height, fill=DARK_ACCENT, outline=PRIMARY_COLOR)
        # Progress bar with gradient effect
        bar_width = (self.progress / 100) * self.width
        self.create_rectangle(0, 0, bar_width, self.height, fill=PRIMARY_COLOR, outline="")
        # Glow effect
        if bar_width > 0:
            self.create_rectangle(max(0, bar_width-10), 0, bar_width, self.height, 
                                 fill=SECONDARY_COLOR, outline="")
        
        self.progress = min(self.progress + 3, 95)
        self.after(30, self.animate)
    
    def complete(self):
        self.is_animating = False
        self.progress = 100
        self.delete("all")
        self.create_rectangle(0, 0, self.width, self.height, fill=DARK_ACCENT, outline=PRIMARY_COLOR)
        self.create_rectangle(0, 0, self.width, self.height, fill=PRIMARY_COLOR, outline="")

def convert_to_pdf(file_path, root, loading_bar):
    """Convert text file to PDF with loading animation"""
    try:
        # Get the file name without extension
        file_name = os.path.splitext(os.path.basename(file_path))[0]
        pdf_file_path = f"{file_name}.pdf"
        
        # Create a PDF file
        c = canvas.Canvas(pdf_file_path, pagesize=letter)
        width, height = letter
        
        # Read the text file and write to PDF
        with open(file_path, 'r') as file:
            text = file.read()
            # Split text into lines and write to PDF
            lines = text.splitlines()
            y = height - 40  # Start from top of the page
            for line in lines:
                c.drawString(40, y, line)
                y -= 12  # Move down for the next line
                if y < 40:  # If we reach the bottom of the page, create a new page
                    c.showPage()
                    y = height - 40
        
        c.save()
        loading_bar.complete()
        
        # Show success message with futuristic style
        root.after(500, lambda: show_success_message(root, pdf_file_path))
        return pdf_file_path
    except Exception as e:
        loading_bar.is_animating = False
        root.after(100, lambda: messagebox.showerror("Error", str(e)))

def show_success_message(root, pdf_path):
    """Show success message in futuristic dialog"""
    msg = tk.Toplevel(root)
    msg.title("✓ Conversion Complete")
    msg.geometry("400x200")
    msg.configure(bg=BG_COLOR)
    msg.resizable(False, False)
    
    # Center the window
    msg.transient(root)
    msg.grab_set()
    
    frame = tk.Frame(msg, bg=BG_COLOR)
    frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    success_label = tk.Label(frame, text="🎉 File Successfully Converted!", 
                            bg=BG_COLOR, fg=PRIMARY_COLOR, 
                            font=("Arial", 14, "bold"))
    success_label.pack(pady=(0, 10))
    
    path_label = tk.Label(frame, text=f"Saved as:\n{pdf_path}", 
                         bg=BG_COLOR, fg=TEXT_COLOR, 
                         font=("Arial", 10), wraplength=350, justify=tk.CENTER)
    path_label.pack(pady=10)
    
    close_btn = tk.Button(frame, text="Close", command=msg.destroy,
                         bg=PRIMARY_COLOR, fg=BG_COLOR,
                         font=("Arial", 10, "bold"), 
                         relief=tk.FLAT, padx=20, pady=5)
    close_btn.pack(pady=(10, 0))

def open_file(root, loading_bar):
    """Open file dialog and convert to PDF"""
    initial_dir = os.path.expanduser("~/Documents")
    file_path = filedialog.askopenfilename(initialdir=initial_dir, 
                                          filetypes=[("Text Files", "*.txt")])
    if file_path:
        loading_bar.start_animation()
        # Run conversion in separate thread to avoid freezing UI
        thread = threading.Thread(target=convert_to_pdf, args=(file_path, root, loading_bar))
        thread.daemon = True
        thread.start()

def create_app():
    root = tk.Tk()
    root.title("AI File Converter - Futuristic Edition")
    
    # Set window size and background color
    root.geometry("500x600")
    root.configure(bg=BG_COLOR)
    root.resizable(False, False)
    
    # Create a frame for better layout
    main_frame = tk.Frame(root, bg=BG_COLOR)
    main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
    
    # Title with gradient effect simulation
    title_label = tk.Label(main_frame, text="╔═══════════════════════╗", 
                          bg=BG_COLOR, fg=PRIMARY_COLOR, 
                          font=("Courier", 12, "bold"))
    title_label.pack(pady=(0, 5))
    
    title_label2 = tk.Label(main_frame, text="  AI FILE CONVERTER  ", 
                           bg=BG_COLOR, fg=SECONDARY_COLOR, 
                           font=("Arial", 18, "bold"))
    title_label2.pack(pady=0)
    
    title_label3 = tk.Label(main_frame, text="╚═══════════════════════╝", 
                           bg=BG_COLOR, fg=PRIMARY_COLOR, 
                           font=("Courier", 12, "bold"))
    title_label3.pack(pady=(5, 20))
    
    # Subtitle
    subtitle_label = tk.Label(main_frame, text="Convert TXT files to PDF instantly", 
                             bg=BG_COLOR, fg=ACCENT_COLOR, 
                             font=("Arial", 11))
    subtitle_label.pack(pady=(0, 30))
    
    # Loading bar (hidden initially)
    loading_bar = LoadingBar(main_frame, width=300, height=20)
    loading_bar.pack(pady=(0, 20))
    
    # Info box
    info_frame = tk.Frame(main_frame, bg=DARK_ACCENT, relief=tk.FLAT)
    info_frame.pack(pady=(0, 20), padx=10, fill=tk.BOTH)
    tk.Label(info_frame, text="─" * 35, bg=DARK_ACCENT, fg=PRIMARY_COLOR,
            font=("Courier", 8)).pack()
    
    info_text = tk.Label(info_frame, text="✓ Simple and Fast\n✓ High Quality Output\n✓ Preserves Formatting",
                        bg=DARK_ACCENT, fg=TEXT_COLOR, 
                        font=("Arial", 10), justify=tk.LEFT, padx=10, pady=10)
    info_text.pack()
    
    tk.Label(info_frame, text="─" * 35, bg=DARK_ACCENT, fg=PRIMARY_COLOR,
            font=("Courier", 8)).pack()
    
    # Convert button
    convert_btn = AnimatedButton(main_frame, "➤ CONVERT TO PDF ➤", 
                                command=lambda: open_file(root, loading_bar),
                                width=280, height=50)
    convert_btn.pack(pady=20)
    
    # Exit button
    exit_btn = AnimatedButton(main_frame, "⊗ EXIT PROGRAM",
                             command=root.quit,
                             width=280, height=45)
    exit_btn.pack(pady=10)
    
    # Footer
    footer_label = tk.Label(main_frame, text="Powered by AI Technology", 
                           bg=BG_COLOR, fg=ACCENT_COLOR, 
                           font=("Arial", 9, "italic"))
    footer_label.pack(side=tk.BOTTOM, pady=(20, 0))

    # Start the Tk event loop
    root.mainloop()

if __name__ == "__main__":
    create_app()
