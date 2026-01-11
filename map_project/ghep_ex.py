import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox

file1_path = ""
file2_path = ""
df1 = None
df2 = None

def select_file1():
    global file1_path, df1
    file1_path = filedialog.askopenfilename(
        title="Chọn File 1",
        filetypes=[("Excel files", "*.xlsx *.xls")]
    )
    entry_file1.delete(0, tk.END)
    entry_file1.insert(0, file1_path)
    if file1_path:
        df1 = pd.read_excel(file1_path)

def select_file2():
    global file2_path, df2
    file2_path = filedialog.askopenfilename(
        title="Chọn File 2",
        filetypes=[("Excel files", "*.xlsx *.xls")]
    )
    entry_file2.delete(0, tk.END)
    entry_file2.insert(0, file2_path)
    if file2_path:
        df2 = pd.read_excel(file2_path)

def merge_files():
    try:
        if df1 is None or df2 is None:
            messagebox.showerror("Lỗi", "Vui lòng chọn cả 2 file trước khi ghép.")
            return

        # map cột file2 → file1 theo tên (case-insensitive)
        cols1_lower = [c.strip().lower() for c in df1.columns]
        cols2_lower = [c.strip().lower() for c in df2.columns]

        rename_map = {}
        for i, col2_lower in enumerate(cols2_lower):
            if col2_lower in cols1_lower:
                # rename file2 cột giống file1
                idx = cols1_lower.index(col2_lower)
                rename_map[df2.columns[i]] = df1.columns[idx]

        df2_renamed = df2.rename(columns=rename_map)

        # Ghép file theo hàng, chỉ lấy cột file1
        df_merged = pd.concat([df1, df2_renamed[df1.columns]], ignore_index=True)

        # Lưu file
        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")]
        )
        if save_path:
            df_merged.to_excel(save_path, index=False)
            messagebox.showinfo("Thành công", "Đã ghép 2 file thành công!")

    except Exception as e:
        messagebox.showerror("Lỗi", str(e))

# === GUI ===
root = tk.Tk()
root.title("Công cụ ghép 2 file Excel")
root.geometry("520x200")

# File 1
tk.Label(root, text="File 1:").pack()
entry_file1 = tk.Entry(root, width=60)
entry_file1.pack()
tk.Button(root, text="Chọn File 1", command=select_file1).pack(pady=3)

# File 2
tk.Label(root, text="File 2:").pack()
entry_file2 = tk.Entry(root, width=60)
entry_file2.pack()
tk.Button(root, text="Chọn File 2", command=select_file2).pack(pady=3)

# Merge button
tk.Button(root, text="Ghép file", command=merge_files, bg="green", fg="white").pack(pady=15)

root.mainloop()
