import json
import os

class Archive:

    def __init__(self, archive_path):
        self.archive_path = archive_path

    def filter_likes(self, outputs_dir: str):
        """
        Reads the like.js file included in Tweeter-issued archive, 
        and separates live and dead tweets into JSON files, each called 
        'likes_live.json' and 'likes_dead.json' in outputs_dir. 
        Returns the number of live tweets.
        """

        file_likes = os.path.join(self.archive_path, "data", "like.js")

        with open(file_likes) as f:
            data = f.read()
            obj = data[data.find("[") : data.rfind("]") + 1]
            tweets = json.loads(obj)

            live = []
            dead = []

            for tw in tweets:
                like = tw["like"]
                if (text := like.get("fullText")) and "learnmore" in text:
                    dead.append(like)
                else:
                    live.append(like)
                    
            file_live = os.path.join(outputs_dir, "likes_live.json")
            file_dead = os.path.join(outputs_dir, "likes_dead.json")

            with open(file_live, "w") as f_live, open(file_dead, "w") as f_dead:
                json.dump(live, f_live, indent=4)
                json.dump(dead, f_dead, indent=4)

            print(f"Saved {len(live)} live and {len(dead)} dead tweets.")

            return len(live)
