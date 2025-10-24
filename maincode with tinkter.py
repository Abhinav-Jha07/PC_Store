import tkinter as tk
from tkinter import messagebox
import mysql.connector as mys
from datetime import date
import sys

con = mys.connect(host='localhost', user='root', password='admin', database='pcstore')
cur = con.cursor()

# --- Main GUI Window ---
root = tk.Tk()
root.title("Tech Zone - PC Builders")
root.geometry("400x400")


# --- SHOW COMPONENTS FUNCTION ---
def show_components():
    win = tk.Toplevel(root)
    win.title("Available Components")
    win.geometry("600x400")

    cur.execute("SELECT * FROM components")
    parts = cur.fetchall()

    text = tk.Text(win)
    text.insert(tk.END, "--- Available Components ---\n\n")
    for part in parts:
        line = f"ID: {part[0]} | Category: {part[1]} | Name: {part[2]} | Price: ₹{part[3]}\n"
        text.insert(tk.END, line)
    text.pack()


# --- PLACE ORDER FUNCTION ---
def place_order():
    win = tk.Toplevel(root)
    win.title("Place PC Order")
    win.geometry("600x700")

    # Show available components first
    cur.execute("SELECT * FROM components ORDER BY category, id")
    components = cur.fetchall()
    
    text = tk.Text(win, height=10)
    

    
    fields = ['CPU ID', 'GPU ID', 'RAM ID', 'Storage ID', 'Cabinet ID', 'Cooler ID']
    entries = {}

    tk.Label(win, text="Enter Component IDs:", font=("Arial", 12, "bold")).pack(pady=10)
    
    for field in fields:
        frame = tk.Frame(win)
        frame.pack(pady=5)
        tk.Label(frame, text=field, width=12).pack(side=tk.LEFT)
        entry = tk.Entry(frame)
        entry.pack(side=tk.LEFT)
        entries[field] = entry

    def submit_order():
        try:
            
            cur.execute("SELECT MAX(id) FROM pc_orders")
            max_id = cur.fetchone()[0]
            if max_id is None:
                oid = 1
            else:
                oid = max_id + 1

            
            component_ids = {
                'cpu': int(entries['CPU ID'].get()),
                'gpu': int(entries['GPU ID'].get()),
                'ram': int(entries['RAM ID'].get()),
                'storage': int(entries['Storage ID'].get()),
                'cabinet': int(entries['Cabinet ID'].get()),
                'cooler': int(entries['Cooler ID'].get())
            }

            
            components_data = {}
            total = 0
            
            for comp_type, comp_id in component_ids.items():
                cur.execute("SELECT name, price FROM components WHERE id = %s", (comp_id,))
                result = cur.fetchone()
                if result is None:
                    messagebox.showerror("Error", "Component ID", comp_id, "not found!")
                    return
                
                components_data[comp_type] = {
                    'name': result[0],
                    'price': result[1]
                }
                total += result[1]

            order_date = str(date.today())

     
            q = """INSERT INTO pc_orders
            (id, cpu, cpu_price, gpu, gpu_price, ram, ram_price, storage, storage_price, 
             cabinet, cabinet_price, cooler, cooler_price, total_price, order_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""

            data = (oid, 
                   components_data['cpu']['name'], components_data['cpu']['price'],
                   components_data['gpu']['name'], components_data['gpu']['price'],
                   components_data['ram']['name'], components_data['ram']['price'],
                   components_data['storage']['name'], components_data['storage']['price'],
                   components_data['cabinet']['name'], components_data['cabinet']['price'],
                   components_data['cooler']['name'], components_data['cooler']['price'],
                   total, order_date)

            cur.execute(q, data)
            con.commit()
            messagebox.showinfo("Success Order",total)
            win.destroy()

        except ValueError:
            messagebox.showerror("Error", "Please enter valid component IDs (numbers only)")
        except Exception as e:
            messagebox.showerror("Error", "Failed to place order:",e)

    tk.Button(win, text="Submit Order", command=submit_order).pack(pady=20)



#customer details
def customer_details():
    win = tk.Toplevel(root)
    win.title("Enter Customer Details")
    win.geometry("350x300")

    tk.Label(win, text="Customer Name").pack()
    name_entry = tk.Entry(win)
    name_entry.pack()

    cur.execute("SELECT MAX(id) FROM pc_orders")
    max_order_id = cur.fetchone()[0]
    if max_order_id is None:
        new_order_id = 1
    else:
        new_order_id = max_order_id + 1


    messagebox.showinfo("Your Order ID", new_order_id)


    tk.Label(win, text="Phone Number").pack()
    phone_entry = tk.Entry(win)
    phone_entry.pack()

    def submit_details():
        try:
            name = name_entry.get()
            order_id = new_order_id
            phone = int(phone_entry.get())

            q = "INSERT INTO customer_details (customer_name, order_id, phone_no) VALUES (%s, %s, %s)"
            cur.execute(q, (name, order_id, phone))
            con.commit()
            messagebox.showinfo("Success", "Customer details saved successfully.")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", "Failed to save details:",e)

    tk.Button(win, text="Submit", command=submit_details).pack(pady=10)


# --- PAYMENT FUNCTION ---
def make_payment():
    win = tk.Toplevel(root)
    win.title("Payment")
    win.geometry("350x400")

    tk.Label(win, text="Customer Name").pack()
    name_entry = tk.Entry(win)
    name_entry.pack()

    tk.Label(win, text="Payment ID").pack()
    payid_entry = tk.Entry(win)
    payid_entry.pack()

    tk.Label(win, text="Select Payment Method").pack()
    method_var = tk.StringVar()
    method_var.set("Credit/Debit Card")

    methods = ["Credit/Debit Card", "UPI", "Net Banking", "Cash on Delivery"]
    for method in methods:
        tk.Radiobutton(win, text=method, variable=method_var, value=method).pack(anchor='w')

    def process_payment():
        name = name_entry.get()
        payid = payid_entry.get()
        method = method_var.get()

        cur.execute("SELECT order_id FROM customer_details WHERE customer_name = %s", (name,))
        res = cur.fetchone()
        if not res:
            messagebox.showerror("Error", "Customer not found.")
            return

        order_id = res[0]
        cur.execute("SELECT total_price FROM pc_orders WHERE id = %s", (order_id,))
        res = cur.fetchone()
        if not res:
            messagebox.showerror("Error", "Order not found.")
            return

        total = res[0]

        try:
            q = "INSERT INTO payments (payment_id, customer_name, total_amount, payment_method) VALUES (%s, %s, %s, %s)"
            cur.execute(q, (payid, name, total, method))
            con.commit()
            messagebox.showinfo("Success", f"Payment of ₹{total} successful via {method}")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Payment failed: {e}")

    tk.Button(win, text="Pay Now", command=process_payment).pack(pady=10)
def exit_program():
    if tk.messagebox.askyesno("Exit", "Are you sure you want to exit?"):
        root.destroy()
        sys.exit()


# --- MAIN MENU BUTTONS ---
tk.Label(root, text="Welcome to TECH ZONE", font=("Helvetica", 16, "bold")).pack(pady=20)

tk.Button(root, text="1. Show All Components", width=30, command=show_components).pack(pady=5)
tk.Button(root, text="2. Place an Order", width=30, command=place_order).pack(pady=5)
tk.Button(root, text="3. Enter Customer Details", width=30, command=customer_details).pack(pady=5)
tk.Button(root, text="4. Make a Payment", width=30, command=make_payment).pack(pady=5)
tk.Button(root, text="5. Exit", width=30, command=exit_program).pack(pady=20)

root.mainloop()
