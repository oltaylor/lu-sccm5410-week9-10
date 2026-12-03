
import threading


from selenium import webdriver
#from datetime import datetime
#from random import randint
from pynput import mouse
from pathlib import Path
import  time


import csv

times = {
    "asda": [],
    "sainsburys": []
}

def save_result(path, pid, sequence, website, task, seconds, clicks):
    new_file = not path.exists()

    with path.open("a", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)

        if new_file:
            writer.writerow(["Participant", "Sequence", "Website", "Task", "Time", "Clicks"])

        writer.writerow([pid, sequence, website, task, seconds, clicks])

def newPage(supermarket: str):
    if supermarket == "asda":
        driver = webdriver.Firefox()
        driver.get("https://www.asda.com/")
    elif supermarket == "sainsburys":
        driver = webdriver.Firefox()
        driver.get("https://www.sainsburys.co.uk/gol-ui/groceries")
    return driver

def run_tasks(supermarket, items, path, pid, sequence):

    for x in range(len(items)):
        print(f"\n{supermarket} - Task {x + 1}")
        input("Waiting for confirmation. Press Enter: ")
        driver = newPage(supermarket)
        clicks = 0
        active = False
        lock = threading.Lock()

        def on_click(px, py, button, pressed):
            nonlocal clicks

            if pressed and button == mouse.Button.left:
                with lock:
                    if active:
                        clicks += 1

        try:
            with mouse.Listener(on_click=on_click):

                with lock:
                    start = time.monotonic()
                    active = True

                print("START")

                while True:

                    current_url = driver.current_url

                    if x == 1:
                        completed = current_url in items[x]

                    elif supermarket == "asda":
                        completed = current_url == items[x]

                    else:
                        completed = items[x] in current_url

                    if completed:

                        with lock:
                            elapsed = round(
                                time.monotonic() - start, 2
                            )
                            active = False
                            final_clicks = clicks

                        website = (
                            "ASDA" if supermarket == "asda"
                            else "Sainsbury's"
                        )

                        save_result(
                            path,
                            pid,
                            sequence,
                            website,
                            f"T{x + 1}",
                            elapsed,
                            final_clicks
                        )

                        print(f"STOP: {elapsed} seconds")
                        print(f"Total clicks: {final_clicks}")
                        print("Result saved.")

                        break

                    time.sleep(0.1)

        finally:
            driver.quit()

def asda(path, pid, sequence):
    asdaItems = [
        "https://www.asda.com/groceries/product/sharing-chocolate-bars/cadbury-dairy-milk-chocolate-bar-180-g/7272395",
        ["https://www.asda.com/groceries/product/frozen-thin-crust-pizza/just-essentials-by-asda-just-essentials-pepperoni-pizza-314g/6528609", "https://www.asda.com/groceries/product/frozen-thin-crust-pizza/just-essentials-by-asda-just-essentials-cheese-tomato-pizza-314g/6528607"],
        "https://www.asda.com/groceries/chilled-food/cheese/cheddar-regional-cheese",
    ]
    run_tasks("asda", asdaItems, path, pid,sequence)




def sainsburys(path, pid, sequence):
    sainsburysItems = [
        "https://www.sainsburys.co.uk/groceries/product/cadbury-dairy-milk-180g-classic-chocolate-bar",
        ["https://www.sainsburys.co.uk/groceries/product/stamford-street-co-306g-cheese-tomato-pizza", "https://www.sainsburys.co.uk/groceries/product/stamford-street-co-305g-pepperoni-pizza"],
        "https://www.sainsburys.co.uk/groceries/browse/chilled-food/cheese/cheddar/"
    ]
    run_tasks("sainsburys", sainsburysItems, path, pid, sequence)

if __name__ == "__main__":

    pid = input("Enter Participant ID (P01-P05): ").strip().upper()

    if pid not in ["P01", "P02", "P03", "P04", "P05"]:
        raise SystemExit("Invalid participant ID.")

    startingNumber = input(
        "Enter 1 for AB or 2 for BA: "
    ).strip()

    if startingNumber not in ["1", "2"]:
        raise SystemExit("Invalid sequence.")

    sequence = "AB" if startingNumber == "1" else "BA"

    folder = Path("results") / "pilot"
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"{pid}.csv"

    if path.exists():
        raise SystemExit(
            "Participant file already exists. Archive it before retesting."
        )

    if sequence == "AB":

        asda(path, pid, sequence)

        input("Complete ASDA SUS, then press Enter.")

        sainsburys(path, pid, sequence)

        input("Complete Sainsbury's SUS, then press Enter.")

    else:

        sainsburys(path, pid, sequence)

        input("Complete Sainsbury's SUS, then press Enter.")

        asda(path, pid, sequence)

        input("Complete ASDA SUS, then press Enter.")

    print("\nStudy completed.")
    print(f"Results saved to: {path}")
