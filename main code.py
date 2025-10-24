import mysql.connector as mys
con=mys.connect(host='localhost',user='root',password='admin',database='pcstore')
cur=con.cursor()



def show_components():
    print("\n--- Available Components ---")
    cur.execute("select * from components")
    parts=cur.fetchall()
    for part in parts:
        print("ID:",part[0],end=' ')
        print("Category:",part[1],end=' ')
        print("Name:", part[2],end=' ')
        print("Price: ₹", part[3],end=' ')
        print()




def placeorder():
    print("-" * 40)
    print("        PLACE PC ORDER")
    print("-" * 40)

    cur.execute("SELECT MAX(id) FROM pc_orders")
    max_id = cur.fetchone()[0]
    if max_id is None:
        oid = 1
    else:
        oid = max_id + 1


    print("\n--- ENTER COMPONENT DETAILS ---")
    cpu = input("Enter CPU Name and Price (e.g. Ryzen 5 5600G,15000) : ")
    gpu = input("Enter GPU Name and Price (e.g. RTX 3060,35000) : ")
    ram = input("Enter RAM Name and Price (e.g. Corsair 16GB,4500) : ")
    storage = input("Enter Storage Name and Price (e.g. Samsung SSD 1TB,5500) : ")
    cabinet = input("Enter Cabinet Name and Price (e.g. NZXT H510,4000) : ")
    cooler = input("Enter Cooler Name and Price (e.g. Cooler Master,2500) : ")

    order_date = '2025-10-14'

    cpu_name, cpu_price = cpu.split(",")
    gpu_name, gpu_price = gpu.split(",")
    ram_name, ram_price = ram.split(",")
    storage_name, storage_price = storage.split(",")
    cabinet_name, cabinet_price = cabinet.split(",")
    cooler_name, cooler_price = cooler.split(",")

    total = int(cpu_price) + int(gpu_price) + int(ram_price) + int(storage_price) + int(cabinet_price) + int(cooler_price)

    q = """INSERT INTO pc_orders(id, cpu, cpu_price, gpu, gpu_price, ram, ram_price, storage, storage_price, cabinet, cabinet_price, cooler, cooler_price, total_price, order_date)
       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
    data = (oid, cpu_name, cpu_price, gpu_name, gpu_price, ram_name, ram_price,
        storage_name, storage_price, cabinet_name, cabinet_price, cooler_name, cooler_price,
        total, order_date)


    cr = con.cursor()
    try:
        cr.execute(q, data)
        con.commit()
        print("-" * 50)
        print("ORDER PLACED SUCCESSFULLY")
        print("Total Price : ₹", total)
        print("Order Date :", order_date)
        print("-" * 50)
    except con.IntegrityError:
        print("Order ID already exists. Please use a different ID.")






def customer_details():
    print("-" * 40)
    print("       customer details  ")
    print("-" * 40)

    customer_name = input("Enter Customer Name: ")
    order_id = int(input("Enter order ID of your purchase: "))
    phone_no=int(input('enter your phone number:'))

 
    q = "insert into customer_details (customer_name,order_id,phone_no) values (%s, %s,%s)"
    data = (customer_name, order_id,phone_no)
    cur.execute(q, data)
    con.commit()

    print("your details  added successfully to your  order.")



def payment():
    print("-" * 40)
    print("       PAYMENT PROCESSING ")
    print("-" * 40)

    customer_name = input("Enter Customer Name: ")

    q1 = "SELECT order_id FROM customer_details WHERE customer_name = %s"
    cur.execute(q1, (customer_name,))
    result = cur.fetchone()

    if result is None:
        print("Customer not found in records.")
        return

    order_id = result[0]

    q2 = "SELECT total_price FROM pc_orders WHERE id = %s"
    cur.execute(q2, (order_id,))
    result = cur.fetchone()

    if result is None:
        print("Order ID not found in order records.")
        return

    total = result[0]

    print("Total Amount to Pay: ₹", total)
    print("\nSelect Payment Method:")
    print("1. Credit/Debit Card")
    print("2. UPI")
    print("3. Net Banking")
    print("4. Cash on Delivery")

    choice = int(input("Enter your choice (1-4): "))

    if choice == 1:
        method = "Credit/Debit Card"
    elif choice == 2:
        method = "UPI"
    elif choice == 3:
        method = "Net Banking"
    elif choice == 4:
        method = "Cash on Delivery"
    else:
        print("Invalid payment method selected.")
        return
    payid=int(input('enter your payment id'))
    q3 = "INSERT INTO payments (payment_id,customer_name, total_amount, payment_method) VALUES (%s, %s, %s, %s)"
    data = (payid,customer_name, total, method)
    cur.execute(q3, data)
    con.commit()

    print("-" * 40)
    print("     PAYMENT SUCCESSFUL")
    print("Payment Method:", method)
    print("Amount Paid: ₹", total)
    print("-" * 40)



def showmenu():
    while True:
        print("@@" * 30)
        print("        WELCOME TO  - PC BUILDERS")
        print("@@" * 30)
        print("Press 1 - Show All Components")
        print("Press 2 - Place an Order")
        print("Press 3 - enter your details for payment")
        print("Press 4 - Make a Payment")
        print("Press 5 - Exit")
        
        try:
            choice = int(input("Enter your choice : "))
        except ValueError:
            print("Please enter a valid number.")
            continue
        
        if choice == 1:
            show_components()
        elif choice == 2:
            placeorder()
        elif choice == 3:
            customer_details()
        elif choice == 4:
            payment()
        elif choice == 5:
            print("Thank you for visiting TECH ZONE!")
            break
        else:
            print("Invalid choice. Please try again.")

showmenu()
