import os

def display_directory_tree(start_path="."):
    """
    Displays the directory tree starting from start_path.
    """
    # Ensure the starting path exists and is a directory
    if not os.path.isdir(start_path):
        print(f"Error: Directory '{start_path}' not found.")
        return

    print(f"{start_path}")
    _walk_dir(start_path, prefix="")


def _walk_dir(directory, prefix=""):
    """
    A recursive helper function to walk the directory and print its contents.
    """
    try:
        # Get a sorted list of items in the directory
        items = sorted(os.listdir(directory))
    except PermissionError:
        print(f"{prefix}└── [Permission Denied]")
        return
        
    # Create pointers for visual representation
    pointers = ["├── "] * (len(items) - 1) + ["└── "]

    for pointer, item in zip(pointers, items):
        path = os.path.join(directory, item)
        print(f"{prefix}{pointer}{item}")

        # If the item is a directory, recurse into it
        if os.path.isdir(path):
            # Determine the prefix for the next level
            extension = "│   " if pointer == "├── " else "    "
            _walk_dir(path, prefix=prefix + extension)


if __name__ == "__main__":
    print("Inspecting current directory...")
    # Call the main function to start displaying the tree from the current directory
    display_directory_tree(".")