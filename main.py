import os
from dotenv import load_dotenv
from enum import Enum
import questionary 
import json
import time
import random

from archive import Archive
from tweet import Tweet

load_dotenv()
TWITTER_ARCHIVE_PATH = os.getenv("TWITTER_ARCHIVE_PATH")

outputs_dir = "./outputs"

class Actions(Enum):
    QUIT        = (0, "Quit")
    FILTER      = (1, "Filter live liked tweets")
    REFILTER    = (2, "Refilter live tweets")
    LIKE        = (3, "Like tweets")
    
    def __init__(self, idx, display_name):
        self.idx = idx
        self.display_name = display_name

def select_action():
    
    selected_action = questionary.select(
        "Select an action to perform.",
        choices=[
            {"name": action.display_name, "value": action}
            for action in Actions
        ],
        pointer="👉 ",
    ).ask()
    
    return selected_action

def load_tweets(file):
    data = file.read()
    obj = data[data.find("[") : data.rfind("]") + 1]
    tweets = json.loads(obj)
    return tweets

def refilter_tweets(twitter: Tweet):
    path_in = questionary.text(
        "Provide path to JSON file of tweets to refilter: ",
    ).ask()      
    path_out = os.path.join(outputs_dir, "refiltered.json")

    with open(path_in, "r") as file_in:
        tweets = load_tweets(file_in)

        restore = []
        for tw in tweets:
            tid = tw.get("tweetId")
            if twitter.canAccess(tid):
                restore.append(tw)

        with open(path_out, "w") as f:
            json.dump(restore, f, indent=4)
            print(f"Restored {len(restore)} tweets.")

def like_tweets(twitter: Tweet): 
    file_tweets = questionary.text(
        "Provide path to JSON file of tweets to like: ", 
    ).ask()

    with open(file_tweets, "r") as f:
        tweets = load_tweets(f)

    # Limit the total work this specific daily run will do
    MAX_DAILY_LIKES = 150
    count = 0

    print(f"Starting daily run. Total queue: {len(tweets)}. Target: {MAX_DAILY_LIKES}")

    while tweets and count < MAX_DAILY_LIKES:
        tw = tweets.pop()
        tid = tw.get("tweetId")

        if twitter.canAccess(tid):
            twitter.favourite(tid)
            count += 1
            print(f"Liked {count}/{MAX_DAILY_LIKES}")
        else: 
            tweets.insert(0, tw)

        # 1. Pacing after EVERY like
        random_sleep(10, 90)

        # 2. Take a "Coffee Break" after every 25 likes to mimic human behavior
        if count % 25 == 0 and count < MAX_DAILY_LIKES:
            print("Taking a 25-minute break to simulate closing the app...")
            time.sleep(25 * 60)

    # Save remaining unliked tweets back to your file for tomorrow's run
    with open(file_tweets, "w") as f:
        json.dump(tweets, f, indent=4)

    print("Daily quota met. Script closing down.")

def random_sleep(min_delay, max_delay):
    seconds = random.uniform(min_delay, max_delay)
    print(f"sleeping for {seconds:.2f}sec...")
    time.sleep(seconds)

def main():

    if not os.path.exists(outputs_dir):
        os.makedirs(outputs_dir)

    archive = Archive(TWITTER_ARCHIVE_PATH)
    twitter = Tweet()

    while True:
        action = select_action()

        if action == Actions.FILTER:
            archive.filter_likes(outputs_dir)

        elif action == Actions.REFILTER:
            refilter_tweets(twitter)

        elif action == Actions.LIKE: 
            like_tweets(twitter)
                 
        else: break


if __name__ == "__main__":
        
    main()
