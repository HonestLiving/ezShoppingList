import tkinter as tk
from tkinter import Frame, Label, Entry, Button, END, Canvas, Scrollbar

# --- File Handling Functions ---

def load_list_from_file(filename):
    """Loads a list from a .txt file. Creates the file if it doesn't exist."""
    try:
        # [FIX] Added encoding="utf-8"
        with open(filename, 'r', encoding="utf-8") as f:
            items = [line.strip() for line in f.readlines()]
        return items
    except FileNotFoundError:
        open(filename, 'w').close() 
        return []

def save_list_to_file(filename, item_list):
    """Saves a list of items to a .txt file, one item per line."""
    # [FIX] Added encoding="utf-8"
    with open(filename, 'w', encoding="utf-8") as f:
        for item in item_list:
            f.write(f"{item}\n")

# --- Main Application Class ---

class ShoppingListApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Shopping List Manager")
        self.root.geometry("700x500") # Set a default size

        # --- Create Top Menu Frame for Refresh Button ---
        menu_frame = Frame(root)
        menu_frame.pack(side=tk.TOP, fill=tk.X, pady=(5,0))

        self.refresh_button = Button(menu_frame, text="↻ Refresh Lists from Files", command=self.refresh_lists)
        self.refresh_button.pack(pady=5)

        # --- Create Main Content Frame to hold the two lists ---
        content_frame = Frame(root)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # --- [FIX] Configure the content_frame's grid to have two equal columns ---
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1) # Make the row expandable

        # --- Create Main List Frames ---
        self.owned_frame = Frame(content_frame)
        self.shop_frame = Frame(content_frame)
        
        # --- [FIX] Place the frames into the new grid ---
        self.owned_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.shop_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=(0, 10))
        
        # --- "Items I Have" (Owned) List ---
        Label(self.owned_frame, text="Items I Have", font=("Arial", 14)).pack()
        
        # --- Scrollable Frame for Owned Items ---
        owned_list_frame = Frame(self.owned_frame, bd=2, relief="sunken")
        owned_list_frame.pack(fill=tk.BOTH, expand=True)
        
        owned_canvas = Canvas(owned_list_frame, borderwidth=0, background="#ffffff")
        self.owned_item_frame = Frame(owned_canvas, background="#ffffff") 
        owned_scrollbar = Scrollbar(owned_list_frame, orient="vertical", command=owned_canvas.yview)
        owned_canvas.configure(yscrollcommand=owned_scrollbar.set)
        
        owned_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        owned_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        owned_canvas.create_window((0,0), window=self.owned_item_frame, anchor="nw")
        
        self.owned_item_frame.bind("<Configure>", lambda e: owned_canvas.configure(scrollregion=owned_canvas.bbox("all")))
        # --- End Scrollable Frame ---

        # --- Add New Item Section (Owned) ---
        owned_add_frame = Frame(self.owned_frame)
        owned_add_frame.pack(fill=tk.X, pady=5)
        self.owned_add_entry = Entry(owned_add_frame)
        self.owned_add_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.owned_add_button = Button(owned_add_frame, text="Add to Owned", command=self.add_item_owned)
        self.owned_add_button.pack(side=tk.RIGHT)

        # --- "Items to Shop" List ---
        Label(self.shop_frame, text="Items to Shop", font=("Arial", 14)).pack()
        
        # --- Scrollable Frame for Shop Items ---
        shop_list_frame = Frame(self.shop_frame, bd=2, relief="sunken")
        shop_list_frame.pack(fill=tk.BOTH, expand=True)

        shop_canvas = Canvas(shop_list_frame, borderwidth=0, background="#ffffff")
        self.shop_item_frame = Frame(shop_canvas, background="#ffffff")
        shop_scrollbar = Scrollbar(shop_list_frame, orient="vertical", command=shop_canvas.yview)
        shop_canvas.configure(yscrollcommand=shop_scrollbar.set)
        
        shop_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        shop_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        shop_canvas.create_window((0,0), window=self.shop_item_frame, anchor="nw")
        
        self.shop_item_frame.bind("<Configure>", lambda e: shop_canvas.configure(scrollregion=shop_canvas.bbox("all")))
        # --- End Scrollable Frame ---
        
        # --- Add New Item Section (Shop) ---
        add_frame = Frame(self.shop_frame)
        add_frame.pack(fill=tk.X, pady=5)
        self.add_entry = Entry(add_frame)
        self.add_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.add_button = Button(add_frame, text="Add to Shop", command=self.add_item)
        self.add_button.pack(side=tk.RIGHT)
        
        # --- Load Initial Data ---
        self.load_lists()

        # --- Set up Save on Close ---
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # --- Helper function to dynamically create item rows ---
    def _create_item_widget(self, parent_frame, item_name, list_type):
        """Creates a row widget (Label + Button) for an item."""
        
        item_frame = Frame(parent_frame, background="#ffffff")
        item_frame.pack(fill=tk.X, expand=True)
        
        label = Label(item_frame, text=item_name, anchor="w", background="#ffffff", font=("Arial", 10))
        label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=2)
        
        del_button = Button(item_frame, text="X", width=2, fg="red", relief=tk.FLAT,
                            command=lambda frame=item_frame: self.delete_item(frame))
        del_button.pack(side=tk.RIGHT, padx=5)

        if list_type == 'owned':
            label.bind("<Button-1>", lambda e, name=item_name, frame=item_frame: self.move_to_shop(name, frame))
        else: # list_type == 'shop'
            label.bind("<Button-1>", lambda e, name=item_name, frame=item_frame: self.move_to_owned(name, frame))

    # --- Helper function to save all data ---
    def _save_all_lists(self):
        """Gets all items from both list frames and saves them to their files."""
        owned_items = []
        for item_frame in self.owned_item_frame.winfo_children():
            label = item_frame.winfo_children()[0]
            owned_items.append(label.cget("text"))
            
        shop_items = []
        for item_frame in self.shop_item_frame.winfo_children():
            label = item_frame.winfo_children()[0]
            shop_items.append(label.cget("text"))
        
        save_list_to_file("itemsOwned.txt", owned_items)
        save_list_to_file("itemsToShop.txt", shop_items)

    # --- Method to load lists ---
    def load_lists(self):
        """Loads items from .txt files and populates the lists."""
        items_owned = load_list_from_file("itemsOwned.txt")
        items_to_shop = load_list_from_file("itemsToShop.txt")

        for item in items_owned:
            self._create_item_widget(self.owned_item_frame, item, 'owned')
            
        for item in items_to_shop:
            self._create_item_widget(self.shop_item_frame, item, 'shop')

    # --- Delete function ---
    def delete_item(self, item_widget_frame):
        """Destroys the item's widget frame and saves the lists."""
        item_widget_frame.destroy()
        self._save_all_lists()

    # --- Move function ---
    def move_to_shop(self, item_name, item_widget_frame):
        """Destroys the 'owned' widget, creates a 'shop' widget, and saves."""
        item_widget_frame.destroy()
        self._create_item_widget(self.shop_item_frame, item_name, 'shop')
        self._save_all_lists()

    # --- Move function ---
    def move_to_owned(self, item_name, item_widget_frame):
        """Destroys the 'shop' widget, creates an 'owned' widget, and saves."""
        item_widget_frame.destroy()
        self._create_item_widget(self.owned_item_frame, item_name, 'owned')
        self._save_all_lists()
            
    # --- Add item function ---
    def add_item(self):
        """Adds a new item from the entry box to the 'To Shop' list and saves."""
        item = self.add_entry.get()
        if item:
            self._create_item_widget(self.shop_item_frame, item, 'shop')
            self.add_entry.delete(0, END)
            self._save_all_lists()

    # --- Add item function ---
    def add_item_owned(self):
        """Adds a new item from the entry box to the 'Owned' list and saves."""
        item = self.owned_add_entry.get()
        if item:
            self._create_item_widget(self.owned_item_frame, item, 'owned')
            self.owned_add_entry.delete(0, END)
            self._save_all_lists()

    # --- Refresh function ---
    def refresh_lists(self):
        """Clears both lists and re-loads them from the .txt files."""
        for widget in self.owned_item_frame.winfo_children():
            widget.destroy()
        for widget in self.shop_item_frame.winfo_children():
            widget.destroy()
            
        self.load_lists()

    # --- Closing function ---
    def on_closing(self):
        """Saves both lists to their files and then closes the app."""
        self._save_all_lists()
        self.root.destroy()

# --- Run the Application ---
if __name__ == "__main__":
    root = tk.Tk()
    app = ShoppingListApp(root)
    root.mainloop()