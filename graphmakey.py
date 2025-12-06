#!/usr/bin/env python3
import os
import subprocess
import sys
from datetime import datetime
from random import randint

import matplotlib.pyplot as plt


# -----------------------------------------------------------
# Run a shell command and return its output
# -----------------------------------------------------------
def run(cmd):
    return subprocess.check_output(
        cmd, shell=True, text=True, errors="ignore", stderr=subprocess.DEVNULL
    )


# -----------------------------------------------------------
# Get all commits oldest → newest
# -----------------------------------------------------------
def get_commit_list(repo):
    # git -C /your/repo log --pretty=format:'%H||%cI' -5
    cmd = f"git -C '{repo}' log --pretty=format:'%H||%cI'"
    output = run(cmd).strip().split("\n")
    commits = []
    for line in output:
        line = line.strip()
        if not line:
            continue
        if "||" not in line:
            # ignore weird lines like "Merge branch..." or empty output
            continue

        sha, date = line.split("||", 1)
        commits.append((sha, date))

    return commits


# -----------------------------------------------------------
# Count inserted occurrences of "var " and "<>" in a diff
# -----------------------------------------------------------
def count_insertions_in_diff(repo, sha):
    cmd = f"git -C '{repo}' show {sha}"
    diff = run(cmd)

    var_count = 0
    diamond_count = 0

    for line in diff.split("\n"):
        # inserted lines only
        if not line.startswith("+") or line.startswith("+++"):
            continue

        code = line[1:]

        # count occurrences
        var_count += code.count("var ")
        diamond_count += code.count("<>")
        if code.count("var ") > 0 and randint(0, 10) == 5:
            print(line)

    return var_count, diamond_count


# -----------------------------------------------------------
# Main scanner
# -----------------------------------------------------------
def scan_repo(repo):
    commits = get_commit_list(repo)

    dates = []
    cumulative_var = []
    cumulative_diamond = []

    running_var = 0
    running_diamond = 0

    print(f"Scanning {len(commits)} commits...\n")

    for sha, date_str in commits:
        # Convert date
        try:
            date = datetime.fromisoformat(date_str.replace(" ", "T"))
        except:
            date = datetime.strptime(date_str.split(" ")[0], "%Y-%m-%d")

        # Count inserted features
        var_add, diamond_add = count_insertions_in_diff(repo, sha)

        running_var += var_add
        running_diamond += diamond_add

        dates.append(date)
        cumulative_var.append(running_var)
        cumulative_diamond.append(running_diamond)

        if randint(0, 1000) % 100 == 0:
            print(f"{sha[:8]} | {date.date()} | +var={var_add} +<>={diamond_add}")

    return dates, cumulative_var, cumulative_diamond


# -----------------------------------------------------------
# Plotting
# -----------------------------------------------------------
def plot_graph(dates, cum_var, cum_diamond, repo):
    # Reverse for chronological order
    dates = dates[::-1]
    # Compute combined cumulative use correctly
    cum_both = [a + b for a, b in zip(cum_var, cum_diamond)]

    plt.figure(figsize=(12, 6))
    # plt.ylim(top=100000)

    plt.plot(dates, cum_var, label="var usage")
    plt.plot(dates, cum_diamond, label="<> usage")
    plt.plot(dates, cum_both, label="type inference (var + <>)")

    plt.xlabel("Year")
    plt.ylabel("Cumulative usage")
    plt.title(f"Java Type Inference Use Over Time\n{repo}\n by Trevor, Samuel, Sean")
    plt.legend()
    plt.tight_layout()
    # plt.savefig("features_over_time.pdf")
    plt.savefig(f"features_over_time.png")
    print("Saved graph: features_over_time.pdf")
    print(f"Saved graph: features_over_time.png")
    # print(f"Saved graph: features_over_time {repo} .png")


# -----------------------------------------------------------
# Entry point
# -----------------------------------------------------------
if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 scan_features.py /path/to/git/repo")
        sys.exit(1)

    repo_path = sys.argv[1]

    if not os.path.isdir(repo_path):
        print("Invalid directory.")
        sys.exit(1)

    dates, cum_var, cum_diamond = scan_repo(repo_path)
    plot_graph(dates, cum_var, cum_diamond, repo_path)
