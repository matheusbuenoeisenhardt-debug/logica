import os
import tkinter as tk
from tkinter import messagebox

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saldos.txt")
U, S, C = "", 1000, "#A7BCFF"

def ld():
    d = {}
    try:
        with open(F, "r", encoding="utf-8") as x:
            for l in x:
                k, v = l.strip().rsplit(";", 1)
                d[k] = int(v)
                if d[k] < 0: raise ValueError
    except: pass
    return d

def sv():
    d = ld()
    d[U] = S
    with open(F, "w", encoding="utf-8") as x:
        for k, v in d.items(): x.write(f"{k};{v}\n")

def ent():
    global U, S
    u, p = eu.get().strip(), ep.get().strip()
    if not u or not p: return messagebox.showerror("Erro", "Preencha tudo.")
    try: d = ld()
    except: return messagebox.showerror("Erro", "Erro ao ler arquivo.")
    U, S = u, d.get(u, 1000)
    ep.delete(0, tk.END)
    fl.pack_forget()
    fm.pack(pady=15)
    lc.config(text=f"Conta: {U}")
    lr.config(text="Escolha no menu.")

def get_v():
    t = ev.get().strip()
    try: v = int(t)
    except:
        messagebox.showerror("Erro", "Valor inválido.")
        return None
    if v <= 0:
        messagebox.showerror("Erro", "Maior que zero.")
        return None
    return v

def sal(): lr.config(text=f"Saldo: R$ {S},00")

def sac():
    global S
    v = get_v()
    if not v: return
    if v > S: return messagebox.showerror("Erro", "Saldo insuficiente.")
    if v == 11: return messagebox.showerror("Erro", "Saque de R$ 11 proibido.")
    
    n, q, r = [100, 50, 20, 10, 5, 2], [0]*6, v
    if r % 2 != 0:
        if r < 5: return messagebox.showerror("Erro", "Impossível.")
        q[4], r = 1, r - 5
    for i in range(6):
        if n[i] != 5: q[i], r = r // n[i], r % n[i]
    
    S -= v
    res = "Saque OK!\n"
    for i in range(6):
        if q[i] > 0: res += f"{q[i]}x R$ {n[i]}\n"
    res += f"Saldo: R$ {S},00"
    lr.config(text=res)
    ev.delete(0, tk.END)

def dep():
    global S
    v = get_v()
    if not v: return
    S += v
    lr.config(text=f"Depósito OK! Saldo: R$ {S},00")
    ev.delete(0, tk.END)

def sai():
    global U
    try: sv()
    except: return messagebox.showerror("Erro", "Erro ao salvar.")
    messagebox.showinfo("Fim", "Até logo!")
    U = ""
    fm.pack_forget()
    fl.pack(pady=25)
    eu.delete(0, tk.END); ep.delete(0, tk.END); ev.delete(0, tk.END); eo.delete(0, tk.END)
    eu.focus_set()

def run_op():
    o = eo.get().strip()
    if o == "1": sal()
    elif o == "2": sac()
    elif o == "3": dep()
    elif o == "4": sai()
    else: messagebox.showerror("Erro", "Opção inválida.")

def close():
    if U: sai()
    root.destroy()

root = tk.Tk()
root.title("Caixa")
root.geometry("520x650")
root.resizable(False, False)
root.config(bg=C)
root.protocol("WM_DELETE_WINDOW", close)

tk.Label(root, text="Caixa Eletrônico", font=("Arial", 22, "bold"), bg=C).pack(pady=20)

fl = tk.Frame(root, bg=C)
fl.pack(pady=25)
tk.Label(fl, text="Informe conta e senha:", bg=C).pack(pady=10)
tk.Label(fl, text="Conta:", bg=C).pack()
eu = tk.Entry(fl, width=28); eu.pack(pady=15)
tk.Label(fl, text="Senha:", bg=C).pack()
ep = tk.Entry(fl, show="*", width=28); ep.pack(pady=5)
tk.Button(fl, text="Entrar", width=20, command=ent).pack(pady=35)

fm = tk.Frame(root, bg=C)
lc = tk.Label(fm, text="", font=("Arial", 12, "bold"), bg=C)
lc.pack(pady=5)
tk.Label(fm, text="Valor (R$):", bg=C).pack()
ev = tk.Entry(fm, width=25); ev.pack(pady=5)

fb = tk.Frame(fm, bg=C)
fb.pack(pady=10)
tk.Button(fb, text="1 - Saldo", width=16, command=sal).grid(row=0, column=0, padx=5, pady=5)
tk.Button(fb, text="2 - Sacar", width=16, command=sac).grid(row=0, column=1, padx=5, pady=5)
tk.Button(fb, text="3 - Depositar", width=16, command=dep).grid(row=1, column=0, padx=5, pady=5)
tk.Button(fb, text="4 - Sair", width=16, command=sai).grid(row=1, column=1, padx=5, pady=5)

lr = tk.Label(fm, text="", bg=C, font=("Arial", 11), justify="left", wraplength=460)
lr.pack(pady=15)
 
tk.Label(fm, text="Opção (1/2/3/4):", bg=C).pack(pady=(10, 0))
eo = tk.Entry(fm, width=8); eo.pack(pady=5)
tk.Button(fm, text="Executar", command=run_op).pack(pady=5)

eu.focus_set()
root.mainloop()