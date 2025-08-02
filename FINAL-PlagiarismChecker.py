import difflib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import re
import webbrowser
import sys
import subprocess
from fpdf import FPDF
import nltk
from nltk.corpus import wordnet

# ---- Uncomment to download NLTK data once ----
# nltk.download("punkt")
# nltk.download("wordnet")
# nltk.download("omw-1.4")

file1_path = None
file2_path = None
report_path = None

def preprocess_text(text):
    return re.sub(r"[^\w\s]", "", text.lower())

def read_file_raw(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def get_synonyms(word):
    syns = set()
    for syn in wordnet.synsets(word):
        for lm in syn.lemmas():
            syns.add(lm.name().lower())
    return syns

def check_plagiarism(f1, f2):
    raw1 = read_file_raw(f1)
    raw2 = read_file_raw(f2)
    w1 = preprocess_text(raw1).split()
    w2 = preprocess_text(raw2).split()

    matcher = difflib.SequenceMatcher(None, w1, w2)
    plag_pct = matcher.ratio() * 100

    matches = set()
    for block in matcher.get_matching_blocks():
        if block.size:
            matches.update(w1[block.a : block.a + block.size])

    paraphrased_pairs = set()
    for x in set(w1):
        for y in set(w2):
            if y in get_synonyms(x):
                paraphrased_pairs.add((x, y))

    para_pct = (len(paraphrased_pairs) / max(len(w1), 1)) * 100
    return plag_pct, para_pct, list(matches), list(paraphrased_pairs)

def highlight_words(text_widget, content, matches, paraphrased_pairs):
    text_widget.delete("1.0", tk.END)
    text_widget.insert(tk.END, content)
    text_widget.tag_configure("match", background="yellow")
    text_widget.tag_configure("para", background="light green")

    for w in matches:
        idx = "1.0"
        while True:
            idx = text_widget.search(rf"\m{w}\M", idx, regexp=True, nocase=True, stopindex=tk.END)
            if not idx:
                break
            end = f"{idx}+{len(w)}c"
            text_widget.tag_add("match", idx, end)
            idx = end

    used = set(matches)
    for a, b in paraphrased_pairs:
        for w in (a, b):
            if w not in used:
                idx = "1.0"
                while True:
                    idx = text_widget.search(rf"\m{w}\M", idx, regexp=True, nocase=True, stopindex=tk.END)
                    if not idx:
                        break
                    end = f"{idx}+{len(w)}c"
                    text_widget.tag_add("para", idx, end)
                    idx = end


def clear_text():
    global file1_path, file2_path

    file1_text.delete("1.0", tk.END)
    file2_text.delete("1.0", tk.END)

    file1_path = None
    file2_path = None
    file1_label.config(text="📁 File 1: Not selected")
    file2_label.config(text="📁 File 2: Not selected")

    progress_var.set(0)
    color_progress_bar(0)
    plag_label.config(text="⚠️ Plagiarism: 0.00%", foreground="#E74C3C")
    para_label.config(text="♻️ Paraphrased: 0.00%")
    open_report_button.config(state=tk.DISABLED)


def save_report_pdf(plag, para, matches, paraphrased_pairs):
    global report_path
    try:
        class PDF(FPDF):
            def header(self):
                self.set_font("helvetica", "B", 16)
                self.cell(0, 10, "Plagiarism Analysis Report", 0, 0, "C")
                self.ln(15)
                
            def footer(self):
                self.set_y(-15)
                self.set_font("helvetica", "I", 8)
                self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")

        pdf = PDF()
        pdf.set_auto_page_break(True, margin=25)
        pdf.add_page()
        
        pdf.set_font("helvetica", "", 10)
        pdf.cell(0, 6, f"Document 1: {os.path.basename(file1_path)}", ln=1)
        pdf.cell(0, 6, f"Document 2: {os.path.basename(file2_path)}", ln=1)
        pdf.ln(10)

        raw1 = read_file_raw(file1_path)
        raw2 = read_file_raw(file2_path)
        w1_len = len(preprocess_text(raw1).split())
        w2_len = len(preprocess_text(raw2).split())

        pdf.set_font("helvetica", "B", 12)
        pdf.cell(0, 10, "Similarity Analysis", ln=1)
        
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(65, 8, "Metric", 1, 0, "C", 1)
        pdf.cell(65, 8, "Value", 1, 0, "C", 1)
        pdf.cell(60, 8, "Status", 1, 1, "C", 1)
        
        pdf.set_font("helvetica", "", 10)
        pdf.cell(65, 8, "Direct Matches", 1)
        pdf.cell(65, 8, f"{plag:.2f}%", 1)
        pdf.cell(60, 8, "High Risk" if plag > 50 else "Low Risk", 1, 1, "C")
        
        pdf.cell(65, 8, "Paraphrased Content", 1)
        pdf.cell(65, 8, f"{para:.2f}%", 1)
        pdf.cell(60, 8, "Review Needed" if para > 30 else "Normal", 1, 1, "C")
        pdf.ln(15)

        pdf.set_font("helvetica", "B", 12)
        pdf.cell(0, 10, "Key Findings", ln=1)
        
        pdf.set_font("helvetica", "", 10)
        conclusion = f"""
        Document Analysis Summary:
        - Document 1 Word Count: {w1_len}
        - Document 2 Word Count: {w2_len}
        - Direct Match Percentage: {plag:.1f}%
        - Paraphrased Content: {para:.1f}%
        
        Risk Assessment: {'High Risk' if plag > 50 else 'Medium Risk' if plag > 25 else 'Low Risk'}
        Recommended Action: {'Immediate review required' if plag > 50 else 'Suggested verification' if plag > 25 else 'No action needed'}
        """
        pdf.multi_cell(0, 6, conclusion.strip())
        pdf.ln(10)

        pdf.set_font("helvetica", "I", 8)
        pdf.cell(0, 6, "Confidential Report - Generated by AI Plagiarism Checker", 0, 1, "C")

        report_path = os.path.abspath("plagiarism_report.pdf")
        pdf.output(report_path)
        open_report_button.config(state=tk.NORMAL)
        
    except Exception as e:
        messagebox.showerror("PDF Error", str(e))
        open_report_button.config(state=tk.DISABLED)
def open_report():
    global report_path
    if not report_path or not os.path.exists(report_path):
        messagebox.showerror("Error", "Report not found! Please run the check first.")
        return

    try:
        if sys.platform.startswith("win"):
            os.startfile(report_path)
        elif sys.platform == "darwin":
            subprocess.run(["open", report_path], check=True)
        else:
            subprocess.run(["xdg-open", report_path], check=True)
    except Exception as e:
        webbrowser.open(f"file:///{report_path}")

def select_file1():
    global file1_path
    file1_path = filedialog.askopenfilename(title="Select First Document")
    if file1_path:
        file1_label.config(text=f"📁 File 1: {os.path.basename(file1_path)}")
        file1_text.delete("1.0", tk.END)
        file1_text.insert(tk.END, read_file_raw(file1_path))

def select_file2():
    global file2_path
    file2_path = filedialog.askopenfilename(title="Select Second Document")
    if file2_path:
        file2_label.config(text=f"📁 File 2: {os.path.basename(file2_path)}")
        file2_text.delete("1.0", tk.END)
        file2_text.insert(tk.END, read_file_raw(file2_path))

def run_checker():
    global file1_path, file2_path

    file1_content = file1_text.get("1.0", tk.END).strip()
    file2_content = file2_text.get("1.0", tk.END).strip()

    if not file1_content or not file2_content:
        messagebox.showerror("Error", "Please provide content in both document areas!")
        return

    if file1_path:
        raw1 = read_file_raw(file1_path)
    else:
        raw1 = file1_content

    if file2_path:
        raw2 = read_file_raw(file2_path)
    else:
        raw2 = file2_content

    with open("temp1.txt", "w", encoding="utf-8") as f:
        f.write(raw1)
    with open("temp2.txt", "w", encoding="utf-8") as f:
        f.write(raw2)

    plag, para, matches, paraphrased_pairs = check_plagiarism("temp1.txt", "temp2.txt")

    highlight_words(file1_text, raw1, matches, paraphrased_pairs)
    highlight_words(file2_text, raw2, matches, paraphrased_pairs)

    animate_progress(int(plag))
    plag_label.config(text=f"⚠️ Plagiarism: {plag:.2f}%", foreground="#E74C3C")
    para_label.config(text=f"♻️ Paraphrased: {para:.2f}%")

    if plag > 50:
        messagebox.showwarning("High Similarity", f"High plagiarism: {plag:.2f}%")

    save_report_pdf(plag, para, matches, paraphrased_pairs)

    os.remove("temp1.txt")
    os.remove("temp2.txt")

def animate_progress(target):
    cur = 0
    def step():
        nonlocal cur
        if cur <= target:
            progress_var.set(cur)
            cur += 1
            root.after(10, step)
    step()

def color_progress_bar(val):
    if val < 30:
        style.configure("TProgressbar", background="green")
    elif val < 60:
        style.configure("TProgressbar", background="yellow")
    else:
        style.configure("TProgressbar", background="red")

root = tk.Tk()
root.title("🧠 AI Plagiarism Checker")
root.configure(bg="#F4F6F8")
root.state("zoomed")

main_canvas = tk.Canvas(root, bg="#F4F6F8", highlightthickness=0)
vsb = ttk.Scrollbar(root, orient="vertical", command=main_canvas.yview)
main_canvas.configure(yscrollcommand=vsb.set)
vsb.pack(side="right", fill="y")
main_canvas.pack(side="left", fill="both", expand=True)

content = tk.Frame(main_canvas, bg="#F4F6F8")
main_canvas.create_window((0, 0), window=content, anchor="nw")
content.bind("<Configure>", lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all")))

style = ttk.Style()
style.theme_use("clam")
style.configure("TButton", font=("Helvetica",12), padding=8, background="#4CAF50", foreground="white")
style.configure("TProgressbar", thickness=20, length=400, maximum=100)


style.configure("TButton", font=("Helvetica", 12), padding=8, background="#4CAF50", foreground="white")
style.map(
    "TButton",
    background=[("active", "#6FCF97"), ("disabled", "#D3D3D3")],
    foreground=[("disabled", "#808080")]
)

ttk.Label(content, text="🧠 AI Plagiarism Checker", font=("Helvetica",24,"bold"), foreground="#4CAF50").pack(pady=20)
file1_label = ttk.Label(content, text="📁 File 1: Not selected"); file1_label.pack(pady=2)
file2_label = ttk.Label(content, text="📁 File 2: Not selected"); file2_label.pack(pady=2)

btn_frame = tk.Frame(content, bg="#F4F6F8")
btn_frame.pack(pady=15)

ttk.Button(btn_frame, text="📂 Select File 1", command=select_file1).grid(row=0, column=0, padx=10)
ttk.Button(btn_frame, text="📂 Select File 2", command=select_file2).grid(row=0, column=1, padx=10)
ttk.Button(btn_frame, text="🧐 Check Plagiarism", command=run_checker).grid(row=0, column=2, padx=10)
open_report_button = ttk.Button(btn_frame, text="📄 Open Report", command=open_report, state=tk.DISABLED)
open_report_button.grid(row=0, column=3, padx=10)
ttk.Button(btn_frame, text="🧹 Clear", command=clear_text).grid(row=0, column=4, padx=10)

progress_var = tk.DoubleVar()
ttk.Progressbar(content, variable=progress_var).pack(pady=15)
color_progress_bar(0)

plag_label = ttk.Label(content, text="⚠️ Plagiarism: 0.00%", font=("Helvetica",14,"bold"), foreground="#E74C3C")
plag_label.pack(pady=5)
para_label = ttk.Label(content, text="♻️ Paraphrased: 0.00%", font=("Helvetica",14,"bold"), foreground="#2980B9")
para_label.pack(pady=5)

frames = tk.Frame(content, bg="#F4F6F8"); frames.pack(pady=20)
f1_panel = tk.Frame(frames, bg="#FFFFFF", bd=1, relief="solid"); f1_panel.grid(row=0, column=0, padx=20)
file1_text = tk.Text(f1_panel, width=60, height=20, wrap="word", font=("Helvetica",12), bg="#FFFFFF", fg="#333333", padx=10, pady=10)
file1_text.pack()
f2_panel = tk.Frame(frames, bg="#FFFFFF", bd=1, relief="solid"); f2_panel.grid(row=0, column=1, padx=20)
file2_text = tk.Text(f2_panel, width=60, height=20, wrap="word", font=("Helvetica",12), bg="#FFFFFF", fg="#333333", padx=10, pady=10)
file2_text.pack()

root.mainloop()
