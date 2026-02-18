import git
import os
import datetime
import time

def get_niresh_pattern():
    """Returns a list of (week_offset, day_offset) for the letters N, I, R, E, S, H."""
    letters = {
        'N': [
            (0,0),(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
            (1,1),(2,2),(3,3),
            (4,0),(4,1),(4,2),(4,3),(4,4),(4,5),(4,6)
        ],
        'I': [
            (0,0),(1,0),(2,0),(3,0),(4,0),
            (2,1),(2,2),(2,3),(2,4),(2,5),
            (0,6),(1,6),(2,6),(3,6),(4,6)
        ],
        'R': [
            (0,0),(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
            (1,0),(2,0),(3,0),(4,1),
            (1,3),(2,3),(3,3),
            (2,4),(3,5),(4,6)
        ],
        'E': [
            (0,0),(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
            (1,0),(2,0),(3,0),(4,0),
            (1,3),(2,3),(3,3),
            (1,6),(2,6),(3,6),(4,6)
        ],
        'S': [
            (1,0),(2,0),(3,0),(4,0),
            (0,1),(0,2),(1,3),(2,3),(3,3),
            (4,4),(4,5),(0,6),(1,6),(2,6),(3,6)
        ],
        'H': [
            (0,0),(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),
            (1,3),(2,3),(3,3),
            (4,0),(4,1),(4,2),(4,3),(4,4),(4,5),(4,6)
        ]
    }
    
    order = ['N', 'I', 'R', 'E', 'S', 'H']
    pattern_points = []
    current_week_offset = 0
    
    for char in order:
        for week, day in letters[char]:
            pattern_points.append((current_week_offset + week, day))
        current_week_offset += 6 # Space between letters
        
    return pattern_points

def clear_git_locks(repo_path='.'):
    lock_files = [
        '.git/index.lock', '.git/HEAD.lock',
        '.git/logs/refs/heads/main.lock', '.git/refs/heads/main.lock'
    ]
    for lock in lock_files:
        path = os.path.join(repo_path, lock)
        if os.path.exists(path):
            try: os.remove(path); print(f"Cleared lock: {lock}")
            except: pass

def create_graph_art(repo_path='.', start_week=8):
    try:
        clear_git_locks(repo_path)
        repo = git.Repo(repo_path)
        
        # Determine active branch name
        try:
            branch_name = repo.active_branch.name
        except TypeError:
            branch_name = 'master' # Safe fallback

        # Ensure initial commit exists
        file_path = os.path.join(repo_path, 'art.md')
        if not os.path.exists(file_path):
            with open(file_path, 'w') as f: f.write("# GitHub Graph Art 2024\n")
            repo.index.add(['art.md'])
            repo.index.commit("Initial commit")

        origin = repo.remote(name='origin')
        
        # 2024-01-01 was Monday. Week 0 Sunday was 2023-12-31.
        ref_date = datetime.datetime(2023, 12, 31)
        points = get_niresh_pattern()
        
        print(f"Creating 'NIRESH' pattern with {len(points)} commits in branch '{branch_name}'...")
        
        for idx, (week, day) in enumerate(points, 1):
            # Calculate target date: ref_date + (start_week + week) weeks + day days
            target_date = ref_date + datetime.timedelta(weeks=start_week + week, days=day)
            git_date = f"{int(target_date.timestamp())} +0000"
            formatted_date = target_date.strftime("%Y-%m-%d")

            # Modify file
            with open(file_path, 'a') as f:
                f.write(f"Contribution for {formatted_date}\n")
            
            repo.index.add(['art.md'])
            commit_msg = f"Art commit for {formatted_date}"
            
            commit = repo.index.commit(commit_msg, author_date=git_date, commit_date=git_date)
            print(f"[{idx}/{len(points)}] Committed: {formatted_date} | Hash: {commit.hexsha[:7]} | Msg: {commit_msg}")
            
        print(f"\nAll {len(points)} commits created successfully.")
        print(f"Pushing to branch '{branch_name}' at {origin.url}...")
        
        # Explicitly push to origin with branch name to avoid "no upstream" error
        origin.push(refspec=f'{branch_name}:{branch_name}')
        print(f"DONE! 'NIRESH' pattern successfully pushed to GitHub for the year 2024.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    confirm = input("This will create a NIRESH pattern in 2024. Continue? (y/n): ")
    if confirm.lower() == 'y':
        create_graph_art()
    else:
        print("Aborted.")
