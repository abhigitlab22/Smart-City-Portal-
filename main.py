"""Tkinter frontend for the Smart City Portal."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from backend.database import get_db_conn
from backend.security import hash_password, verify_password
from backend.notifications import send_sms
from config import AGENCY_MASTER_PASSWORD, REFRESH_INTERVAL_MS

db = get_db_conn()
cursor = db.cursor(buffered=True)

# ---------------- GUI - main ----------------
root = tk.Tk()
root.title("Smart City Portal")
root.geometry("380x320")

# ---------- Citizen registration ----------
def register_citizen_window():
    win = tk.Toplevel(root)
    win.title("Citizen Registration")
    win.geometry("380x320")

    ttk.Label(win, text="Username:").pack(anchor='w', padx=12, pady=(10,0))
    ent_user = ttk.Entry(win)
    ent_user.pack(fill='x', padx=12)

    ttk.Label(win, text="Password:").pack(anchor='w', padx=12, pady=(10,0))
    ent_pass = ttk.Entry(win, show='*')
    ent_pass.pack(fill='x', padx=12)

    ttk.Label(win, text="Location (area):").pack(anchor='w', padx=12, pady=(10,0))
    ent_loc = ttk.Entry(win)
    ent_loc.pack(fill='x', padx=12)

    ttk.Label(win, text="Phone (+CCXXXXXXXXXX):").pack(anchor='w', padx=12, pady=(10,0))
    ent_phone = ttk.Entry(win)
    ent_phone.pack(fill='x', padx=12)

    def do_register():
        username = ent_user.get().strip()
        password = ent_pass.get().strip()
        location = ent_loc.get().strip()
        phone = ent_phone.get().strip()
        if not (username and password and location and phone):
            messagebox.showerror("Error", "All fields required")
            return
        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            messagebox.showerror("Error", "Username already exists")
            return
        hashed = hash_password(password)
        cursor.execute("INSERT INTO users (username, password, role, location, phone) VALUES (%s,%s,'citizen',%s,%s)",
                       (username, hashed, location, phone))
        db.commit()
        send_sms(phone, f"Hello {username}, your citizen account has been created.")
        messagebox.showinfo("Success", "Registered successfully. You can now login.")
        win.destroy()

    ttk.Button(win, text="Register", command=do_register).pack(pady=14)

# ---------- Agency master password gate ----------
def prompt_agency_master():
    mp = simpledialog.askstring("Agency Access", "Enter agency master password:", show='*', parent=root)
    if mp == AGENCY_MASTER_PASSWORD:
        agency_home()
    else:
        messagebox.showerror("Error", "Incorrect master password")

# ---------- Agency register ----------
def register_agency_window():
    win = tk.Toplevel(root)
    win.title("Agency Registration")
    win.geometry("420x380")

    ttk.Label(win, text="Agency Name:").pack(anchor='w', padx=12, pady=(10,0))
    ent_agname = ttk.Entry(win)
    ent_agname.pack(fill='x', padx=12)

    ttk.Label(win, text="Login Username:").pack(anchor='w', padx=12, pady=(10,0))
    ent_user = ttk.Entry(win)
    ent_user.pack(fill='x', padx=12)

    ttk.Label(win, text="Password:").pack(anchor='w', padx=12, pady=(10,0))
    ent_pass = ttk.Entry(win, show='*')
    ent_pass.pack(fill='x', padx=12)

    ttk.Label(win, text="Phone (+CCXXXXXXXXXX):").pack(anchor='w', padx=12, pady=(10,0))
    ent_phone = ttk.Entry(win)
    ent_phone.pack(fill='x', padx=12)

    ttk.Label(win, text="Service Locations (comma-separated):").pack(anchor='w', padx=12, pady=(10,0))
    ent_locs = ttk.Entry(win)
    ent_locs.pack(fill='x', padx=12)

    def do_register():
        agency_name = ent_agname.get().strip()
        username = ent_user.get().strip()
        password = ent_pass.get().strip()
        phone = ent_phone.get().strip()
        locs_text = ent_locs.get().strip()
        if not (agency_name and username and password and phone and locs_text):
            messagebox.showerror("Error", "All fields required")
            return
        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            messagebox.showerror("Error", "Username already exists")
            return
        hashed = hash_password(password)
        cursor.execute("INSERT INTO users (username, password, role, phone) VALUES (%s,%s,'agency',%s)",
                       (username, hashed, phone))
        db.commit()
        user_id = cursor.lastrowid
        cursor.execute("INSERT INTO agencies (user_id, agency_name) VALUES (%s, %s)", (user_id, agency_name))
        db.commit()
        agency_id = cursor.lastrowid
        for loc in [l.strip() for l in locs_text.split(",") if l.strip()]:
            cursor.execute("INSERT INTO agency_locations (agency_id, location) VALUES (%s, %s)", (agency_id, loc))
        db.commit()
        send_sms(phone, f"Hello {agency_name}, your agency account has been created.")
        messagebox.showinfo("Success", "Agency registered successfully")
        win.destroy()

    ttk.Button(win, text="Register Agency", command=do_register).pack(pady=14)

# ---------- Agency home ----------
def agency_home():
    win = tk.Toplevel(root)
    win.title("Agency Access")
    win.geometry("340x180")
    ttk.Label(win, text="Agency Portal").pack(pady=10)
    ttk.Button(win, text="Register Agency", command=register_agency_window).pack(pady=6)
    ttk.Button(win, text="Agency Login", command=lambda: login_window('agency')).pack(pady=6)

# ---------- Login ----------
def login_window(role='citizen'):
    win = tk.Toplevel(root)
    win.title(f"{role.capitalize()} Login")
    win.geometry("360x220")

    ttk.Label(win, text="Username:").pack(anchor='w', padx=12, pady=(10,0))
    ent_user = ttk.Entry(win)
    ent_user.pack(fill='x', padx=12)

    ttk.Label(win, text="Password:").pack(anchor='w', padx=12, pady=(10,0))
    ent_pass = ttk.Entry(win, show='*')
    ent_pass.pack(fill='x', padx=12)

    def do_login():
        username = ent_user.get().strip()
        password = ent_pass.get().strip()
        if not (username and password):
            messagebox.showerror("Error", "Username & password required")
            return
        cursor.execute("SELECT id, password, role, location, phone FROM users WHERE username=%s", (username,))
        r = cursor.fetchone()
        if not r:
            messagebox.showerror("Error", "Invalid credentials")
            return
        user_id, stored_hash, user_role, location, phone = r
        if user_role != role:
            messagebox.showerror("Error", f"This account is not a {role} account")
            return
        if not verify_password(password, stored_hash):
            messagebox.showerror("Error", "Invalid credentials")
            return
        messagebox.showinfo("Success", f"Welcome {username} ({role})")
        win.destroy()
        if role == 'citizen':
            open_citizen_portal(user_id)
        else:
            open_agency_portal(user_id)

    ttk.Button(win, text="Login", command=do_login).pack(pady=12)

# ---------- Citizen portal ----------
def open_citizen_portal(user_id):
    win = tk.Toplevel(root)
    win.title("Citizen Portal")
    win.geometry("700x520")

    cursor.execute("SELECT username, location, phone FROM users WHERE id=%s", (user_id,))
    uname, u_location, u_phone = cursor.fetchone()
    ttk.Label(win, text=f"Citizen: {uname}  |  Location: {u_location}").pack(anchor='w', padx=8, pady=6)

    frm_submit = ttk.LabelFrame(win, text="File a Complaint")
    frm_submit.pack(fill='x', padx=8, pady=6)

    ttk.Label(frm_submit, text="Description:").pack(anchor='w', padx=6, pady=(6,0))
    txt_desc = tk.Text(frm_submit, height=5)
    txt_desc.pack(fill='x', padx=6, pady=4)

    ttk.Label(frm_submit, text="Location (area):").pack(anchor='w', padx=6)
    ent_loc = ttk.Entry(frm_submit)
    ent_loc.pack(fill='x', padx=6, pady=(0,6))
    ent_loc.insert(0, u_location or "")

    def submit_complaint():
        desc = txt_desc.get("1.0", tk.END).strip()
        loc = ent_loc.get().strip()
        if not (desc and loc):
            messagebox.showerror("Error", "Description and location required")
            return
        cursor.execute("SELECT agency_id FROM agency_locations WHERE LOWER(location)=LOWER(%s) LIMIT 1", (loc,))
        r = cursor.fetchone()
        agency_id = r[0] if r else None
        cursor.execute("INSERT INTO complaints (citizen_id, agency_id, description, location, status) VALUES (%s,%s,%s,%s,'Pending')",
                       (user_id, agency_id, desc, loc))
        db.commit()
        if agency_id:
            cursor.execute("SELECT users.phone, agencies.agency_name FROM agencies JOIN users ON agencies.user_id = users.id WHERE agencies.id=%s", (agency_id,))
            a = cursor.fetchone()
            if a:
                a_phone, a_name = a
                send_sms(a_phone, f"New complaint assigned to {a_name} for location {loc}.")
        messagebox.showinfo("Success", "Complaint submitted")
        txt_desc.delete("1.0", tk.END)

    ttk.Button(frm_submit, text="Submit Complaint", command=submit_complaint).pack(padx=8, pady=8)

    frm_view = ttk.LabelFrame(win, text="My Complaints (auto-refresh)")
    frm_view.pack(fill='both', expand=True, padx=8, pady=6)
    tree = ttk.Treeview(frm_view, columns=("ID","Location","Short","Status","Updated"), show="headings")
    for h,w in [("ID",40),("Location",120),("Short",300),("Status",100),("Updated",130)]:
        tree.heading(h, text=h)
        tree.column(h, width=w, anchor='w')
    tree.pack(fill='both', expand=True, padx=4, pady=4)

    def refresh_my_complaints():
        for row in tree.get_children():
            tree.delete(row)
        cursor.execute("SELECT id, location, description, status, updated_at FROM complaints WHERE citizen_id=%s ORDER BY created_at DESC", (user_id,))
        for cid, loc, desc, status, updated in cursor.fetchall():
            short = desc if len(desc)<=60 else desc[:57]+"..."
            tree.insert("", tk.END, values=(cid, loc, short, status, str(updated)))
        frm_view.after(REFRESH_INTERVAL_MS, refresh_my_complaints)

    refresh_my_complaints()
    win.mainloop()

# ---------- Agency portal ----------
def open_agency_portal(user_id):
    win = tk.Toplevel(root)
    win.title("Agency Portal")
    win.geometry("900x640")

    cursor.execute("SELECT agencies.id, agencies.agency_name, users.phone FROM agencies JOIN users ON agencies.user_id = users.id WHERE users.id=%s", (user_id,))
    row = cursor.fetchone()
    if not row:
        messagebox.showerror("Error", "Agency profile not found")
        win.destroy()
        return
    agency_id, agency_name, a_phone = row
    ttk.Label(win, text=f"Agency: {agency_name} (ID {agency_id})").pack(anchor='w', padx=8, pady=6)

    frm_loc = ttk.LabelFrame(win, text="Service Locations")
    frm_loc.pack(fill='x', padx=8, pady=6)
    lb_locs = tk.Listbox(frm_loc, height=4)
    lb_locs.pack(side='left', fill='x', expand=True, padx=4, pady=4)
    def load_locations():
        lb_locs.delete(0, tk.END)
        cursor.execute("SELECT id, location FROM agency_locations WHERE agency_id=%s ORDER BY id", (agency_id,))
        for lid, loc in cursor.fetchall():
            lb_locs.insert(tk.END, f"{lid}: {loc}")
    load_locations()
    frm_loc_controls = ttk.Frame(frm_loc)
    frm_loc_controls.pack(side='right', padx=6)
    ent_new_loc = ttk.Entry(frm_loc, width=30)
    ent_new_loc.pack(pady=(10,4), padx=6)
    def add_loc():
        loc = ent_new_loc.get().strip()
        if not loc:
            messagebox.showerror("Error", "Enter a location")
            return
        cursor.execute("INSERT INTO agency_locations (agency_id, location) VALUES (%s, %s)", (agency_id, loc))
        db.commit()
        ent_new_loc.delete(0, tk.END)
        load_locations()
    def remove_loc():
        sel = lb_locs.curselection()
        if not sel:
            messagebox.showerror("Error", "Select location to remove")
            return
        item = lb_locs.get(sel[0])
        lid = int(item.split(":")[0])
        cursor.execute("DELETE FROM agency_locations WHERE id=%s", (lid,))
        db.commit()
        load_locations()
    ttk.Button(frm_loc_controls, text="Add", command=add_loc).pack(pady=6)
    ttk.Button(frm_loc_controls, text="Remove Selected", command=remove_loc).pack(pady=6)

    frm_compl = ttk.LabelFrame(win, text="Complaints (auto-check every 5s with alerts)")
    frm_compl.pack(fill='both', expand=True, padx=8, pady=6)
    tree = ttk.Treeview(frm_compl, columns=("ID","Citizen","Location","Short","Status","Updated"), show="headings")
    for h,w in [("ID",50),("Citizen",120),("Location",120),("Short",300),("Status",100),("Updated",150)]:
        tree.heading(h, text=h)
        tree.column(h, width=w, anchor='w')
    tree.pack(fill='both', expand=True, padx=4, pady=4)
    scr = ttk.Scrollbar(frm_compl, orient='vertical', command=tree.yview)
    tree.configure(yscrollcommand=scr.set)
    scr.pack(side='right', fill='y')

    last_seen_ids = set()
    def refresh_complaints(alert_new=False):
        nonlocal last_seen_ids
        for r in tree.get_children():
            tree.delete(r)
        cursor.execute("SELECT location FROM agency_locations WHERE agency_id=%s", (agency_id,))
        locs = [l[0] for l in cursor.fetchall()]
        if not locs:
            rows = []
        else:
            placeholders = ",".join(["%s"]*len(locs))
            query = f"SELECT c.id, u.username, c.location, c.description, c.status, c.updated_at, c.citizen_id FROM complaints c JOIN users u ON c.citizen_id = u.id WHERE c.location IN ({placeholders}) ORDER BY c.created_at DESC"
            cursor.execute(query, tuple(locs))
            rows = cursor.fetchall()
        current_ids = set()
        for cid, citizen_name, loc, desc, status, updated, citizen_id in rows:
            current_ids.add(cid)
            short = desc if len(desc)<=100 else desc[:97]+"..."
            tree.insert("", tk.END, values=(cid, citizen_name, loc, short, status, str(updated)))
        new_ids = current_ids - last_seen_ids
        if alert_new and new_ids:
            for nid in sorted(new_ids):
                messagebox.showinfo("New Complaint Alert", f"New complaint (ID {nid}) assigned to your service locations.")
        last_seen_ids = current_ids

    def periodic_check():
        refresh_complaints(alert_new=True)
        win.after(REFRESH_INTERVAL_MS, periodic_check)

    def mark_inprogress():
        sel = tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a complaint")
            return
        cid = tree.item(sel[0])['values'][0]
        cursor.execute("UPDATE complaints SET status='In Progress' WHERE id=%s AND agency_id=%s", (cid, agency_id))
        db.commit()
        cursor.execute("SELECT users.phone, users.username FROM users JOIN complaints ON users.id = complaints.citizen_id WHERE complaints.id=%s", (cid,))
        row = cursor.fetchone()
        if row:
            c_phone, c_user = row
            send_sms(c_phone, f"Your complaint ID {cid} is now In Progress.")
        refresh_complaints(alert_new=False)

    def mark_resolved():
        sel = tree.selection()
        if not sel:
            messagebox.showerror("Error", "Select a complaint")
            return
        cid = tree.item(sel[0])['values'][0]
        cursor.execute("UPDATE complaints SET status='Resolved' WHERE id=%s AND agency_id=%s", (cid, agency_id))
        db.commit()
        cursor.execute("SELECT users.phone, users.username FROM users JOIN complaints ON users.id = complaints.citizen_id WHERE complaints.id=%s", (cid,))
        row = cursor.fetchone()
        if row:
            c_phone, c_user = row
            send_sms(c_phone, f"Your complaint ID {cid} has been marked Resolved.")
        refresh_complaints(alert_new=False)

    btns = ttk.Frame(win)
    btns.pack(fill='x', padx=8, pady=4)
    ttk.Button(btns, text="Mark In Progress", command=mark_inprogress).pack(side='left', padx=6)
    ttk.Button(btns, text="Mark Resolved", command=mark_resolved).pack(side='left', padx=6)
    ttk.Button(btns, text="Refresh Now", command=lambda: refresh_complaints(alert_new=False)).pack(side='left', padx=6)

    refresh_complaints(alert_new=False)
    periodic_check()
    win.mainloop()

# ---------- main screen ----------
ttk.Label(root, text="Smart City Portal", font=('TkDefaultFont', 14, 'bold')).pack(pady=12)
ttk.Button(root, text="Citizen: Register", width=36, command=register_citizen_window).pack(pady=6)
ttk.Button(root, text="Citizen: Login", width=36, command=lambda: login_window('citizen')).pack(pady=6)
ttk.Separator(root, orient='horizontal').pack(fill='x', pady=8, padx=8)
ttk.Button(root, text="Agency Portal (master password required)", width=36, command=prompt_agency_master).pack(pady=6)
ttk.Button(root, text="Exit", width=36, command=root.quit).pack(pady=6)
