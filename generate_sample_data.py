"""Script to generate sample GitHub Archive data for testing."""
import gzip
import json
from datetime import datetime, timedelta
from pathlib import Path
import random

# Define paths
BASE_DIR = Path(__file__).parent
DATA_SOURCE_DIR = BASE_DIR / "data" / "source"

# Sample data
ACTORS = [
    {"id": 1, "login": "user1", "avatar_url": "https://avatars.githubusercontent.com/u/1"},
    {"id": 2, "login": "user2", "avatar_url": "https://avatars.githubusercontent.com/u/2"},
    {"id": 3, "login": "user3", "avatar_url": "https://avatars.githubusercontent.com/u/3"},
    {"id": 4, "login": "user4", "avatar_url": "https://avatars.githubusercontent.com/u/4"},
    {"id": 5, "login": "user5", "avatar_url": "https://avatars.githubusercontent.com/u/5"},
]

REPOS = [
    {"id": 101, "name": "python/cpython", "url": "https://api.github.com/repos/python/cpython"},
    {"id": 102, "name": "golang/go", "url": "https://api.github.com/repos/golang/go"},
    {"id": 103, "name": "kubernetes/kubernetes", "url": "https://api.github.com/repos/kubernetes/kubernetes"},
    {"id": 104, "name": "torvalds/linux", "url": "https://api.github.com/repos/torvalds/linux"},
    {"id": 105, "name": "flutter/flutter", "url": "https://api.github.com/repos/flutter/flutter"},
]

EVENT_TYPES = ["PushEvent", "CreateEvent", "PullRequestEvent", "IssuesEvent", "WatchEvent"]


def generate_github_event(event_id, timestamp, day=None):
    """Generate a sample GitHub event."""
    actor = random.choice(ACTORS)
    repo = random.choice(REPOS)
    event_type = random.choice(EVENT_TYPES)
    
    event = {
        "id": str(event_id),
        "type": event_type,
        "actor": actor,
        "repo": repo,
        "payload": {
            "action": random.choice(["opened", "closed", "synchronize"]),
            "number": random.randint(1, 1000),
        },
        "public": random.choice([True, False]),
        "created_at": timestamp.isoformat() + "Z",
    }
    
    # Add organization occasionally
    if random.random() > 0.7:
        event["org"] = {
            "id": random.randint(1, 1000),
            "login": f"org{random.randint(1, 5)}",
        }
    
    return event


def generate_sample_data():
    """Generate sample GitHub Archive data for 5 days."""
    DATA_SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Start timestamp: 2023-01-01 00:00:00
    base_timestamp = datetime(2023, 1, 1, 0, 0, 0)
    
    for day in range(1, 6):
        filepath = DATA_SOURCE_DIR / f"day_{day}.json.gz"
        
        print(f"Generating data for day {day}...")
        
        with gzip.open(filepath, "wt", encoding="utf-8") as f:
            # Generate ~1000 events per day
            num_events = 1000
            
            for i in range(num_events):
                # Generate timestamp throughout the day
                event_timestamp = base_timestamp + timedelta(days=day - 1, hours=i % 24, minutes=(i // 24) * 15)
                event_id = f"day{day}_{i:06d}"
                
                event = generate_github_event(event_id, event_timestamp, day=day)
                
                # For day 3, add the device_fingerprint field to some events
                if day == 3 and i % 3 == 0:  # Add to roughly 1/3 of day 3 events
                    event["device_fingerprint"] = f"fp_{random.randint(1000, 9999)}"
                
                # Write event as JSON line
                f.write(json.dumps(event) + "\n")
        
        print(f"  ✓ Created {filepath} with {num_events} events")
    
    print("\n✓ Sample data generation complete!")


if __name__ == "__main__":
    generate_sample_data()
