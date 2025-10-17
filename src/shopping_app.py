import tkinter as tk
from tkinter import Listbox, Frame, Label, Entry, Button, END

# --- File Handling Functions ---
# (These are unchanged)

def load_list_from_file(filename):
    """Loads a list from a .txt file. Creates the file if it doesn't exist."""
    try:
        with open(filename, 'r') as f:
            items = [line.strip() for line in f.readlines()]
        return items
    except FileNotFoundError:
        open(filename, 'w').close() 
        return []

def save_list_to_file(filename, item_list):
    """Saves a list of items to a .txt file, one item per line."""
    with open(filename, 'w') as f:
        for item in item_list:
            f.write(f"{item}\n")

# --- Main Application Class ---

class ShoppingListApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Shopping List Manager")

        # --- Create Top Menu Frame for Refresh Button ---
        menu_frame = Frame(root)
        menu_frame.pack(side=tk.TOP, fill=tk.X, pady=(5,0))

        self.refresh_button = Button(menu_frame, text="↻ Refresh Lists from Files", command=self.refresh_lists)
        self.refresh_button.pack(pady=5)

        # --- Create Main Content Frame to hold the two lists ---
        content_frame = Frame(root)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # --- Create Main List Frames ---
        self.owned_frame = Frame(content_frame)
        self.owned_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.shop_frame = Frame(content_frame)
        self.shop_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- "Items I Have" (Owned) List ---
        Label(self.owned_frame, text="Items I Have", font=("Arial", 14)).pack()
        self.owned_listbox = Listbox(self.owned_frame, height=20, width=30, selectbackground="#a6a6a6")
        self.owned_listbox.pack(fill=tk.BOTH, expand=True)
        self.owned_listbox.bind("<ButtonRelease-1>", self.move_to_shop)

        # --- Add New Item Section (Owned) ---
        owned_add_frame = Frame(self.owned_frame)
        owned_add_frame.pack(fill=tk.X, pady=5)
        
        self.owned_add_entry = Entry(owned_add_frame)
        self.owned_add_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.owned_add_button = Button(owned_add_frame, text="Add to Owned", command=self.add_item_owned)
        self.owned_add_button.pack(side=tk.RIGHT)

        # --- "Items to Shop" List ---
        Label(self.shop_frame, text="Items to Shop", font=("Arial", 14)).pack()
        self.to_shop_listbox = Listbox(self.shop_frame, height=20, width=30, selectbackground="#a6a6a6")
        self.to_shop_listbox.pack(fill=tk.BOTH, expand=True)
        self.to_shop_listbox.bind("<ButtonRelease-1>", self.move_to_owned)
        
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

    # --- [NEW] Helper function to save all data ---
    def _save_all_lists(self):
        """Gets all items from both listboxes and saves them to their files."""
        owned_items = self.owned_listbox.get(0, END)
        shop_items = self.to_shop_listbox.get(0, END)
        
        save_list_to_file("itemsOwned.txt", owned_items)
        save_list_to_file("itemsToShop.txt", shop_items)

    def load_lists(self):
        """Loads items from .txt files and populates the listboxes."""
        items_owned = load_list_from_file("itemsOwned.txt")
        items_to_shop = load_list_from_file("itemsToShop.txt")

        for item in items_owned:
            self.owned_listbox.insert(END, item)
            
        for item in items_to_shop:
            self.to_shop_listbox.insert(END, item)

    # --- [UPDATED] Method ---
    def move_to_shop(self, event):
        """Moves the selected item from 'Owned' to 'To Shop' and saves."""
        try:
            selected_index = self.owned_listbox.curselection()[0]
            item = self.owned_listbox.get(selected_index)
            
            # Update UI
            self.owned_listbox.delete(selected_index)
            self.to_shop_listbox.insert(END, item)
            
            # Save both files
            self._save_all_lists()
        except IndexError:
            pass 

    # --- [UPDATED] Method ---
    def move_to_owned(self, event):
        """Moves the selected item from 'To Shop' to 'Owned' and saves."""
        try:
            selected_index = self.to_shop_listbox.curselection()[0]
            item = self.to_shop_listbox.get(selected_index)
            
            # Update UI
            self.to_shop_listbox.delete(selected_index)
            self.owned_listbox.insert(END, item)
            
            # Save both files
            self._save_all_lists()
        except IndexError:
            pass
            
    # --- [UPDATED] Method ---
    def add_item(self):
        """Adds a new item from the entry box to the 'To Shop' list and saves."""
        item = self.add_entry.get()
        if item:
            self.to_shop_listbox.insert(END, item)
            self.add_entry.delete(0, END)
            
            # Save both files
            self._save_all_lists()

    # --- [UPDATED] Method ---
    def add_item_owned(self):
        """Adds a new item from the entry box to the 'Owned' list and saves."""
        item = self.owned_add_entry.get()
        if item:
            self.owned_listbox.insert(END, item)
            self.owned_add_entry.delete(0, END)

            # Save both files
            self._save_all_lists()

    def refresh_lists(self):
        """Clears both lists and re-loads them from the .txt files."""
        self.owned_listbox.delete(0, END)
        self.to_shop_listbox.delete(0, END)
        self.load_lists()

    # --- [UPDATED] Method ---
    def on_closing(self):
        """Saves both lists to their files and then closes the app."""
        # All saving is now handled by other functions, but we
        # run it one last time just in case.
        self._save_all_lists()
        self.root.destroy()

# --- Run the Application ---
if __name__ == "__main__":
    root = tk.Tk()
    app = ShoppingListApp(root)
    root.mainloop()