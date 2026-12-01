from sys import argv, exit

if __name__ == "__main__":
    if len(argv) != 2:
        print("Usage a_maze_ing.py <file>")
        exit(1)
    # save file name
    file_name: str = argv[1]
    print(file_name)
