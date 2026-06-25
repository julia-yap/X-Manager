import json
from urllib import request, parse, error
import os
from dotenv import load_dotenv
import configs.request_configs as configs
import configs.gql_configs as gql_configs

load_dotenv()

class Tweet:

    def __init__(self):
        self.XGRAPHQL_URI = os.getenv("XGRAPHQL_URI")
        self.QID_TWEETRESULTBYID = os.getenv("QID_TWEETRESULTBYID")
        self.QID_FAVOURITE = os.getenv("QID_FAVOURITE")

    def canAccess(self, tweet_id: str):

        variables = { "tweetId": tweet_id } | gql_configs.VARIABLES 
        features = gql_configs.FEATURES
        fieldToggles = gql_configs.FIELDTOGGLES

        query_params = parse.urlencode(
            {
                "variables": json.dumps(variables, separators=(",", ":")),
                "features": json.dumps(features, separators=(",", ":")),
                "fieldToggles": json.dumps(fieldToggles, separators=(",", ":")),
            }
        )

        url = f"{self.XGRAPHQL_URI}/{self.QID_TWEETRESULTBYID}/TweetResultByRestId?{query_params}"
        req = request.Request(url, headers=configs.HEADERS, method="GET")
        
        try:
            with request.urlopen(req) as res:
                html = res.read().decode("utf-8")
                html_data = json.loads(html)
                accessible = bool(
                    html_data["data"]["tweetResult"]
                    and
                    html_data["data"]["tweetResult"]["result"]["__typename"]
                    != "TweetUnavailable"
                )
                return accessible

        except error.HTTPError as e:
            print(f"HTTP Error Status: {e.code}")
            error_response = e.read().decode("utf-8")
            print("Server Response:", error_response)

    def favourite(self, tweet_id: str):

        url = f"{self.XGRAPHQL_URI}/{self.QID_FAVOURITE}/FavoriteTweet"
        payload = {
            "variables": {"tweet_id": tweet_id},
            "queryId": self.QID_FAVOURITE,
        }
        data = json.dumps(payload).encode("utf-8")
        req = request.Request(url, data=data, headers=configs.HEADERS, method="POST")

        try:
            with request.urlopen(req) as res:
                html = res.read().decode("utf-8")
                html_data = json.loads(html)
                
                if "errors" in html_data: 
                    first_error = html_data["errors"][0]
                    error_code = first_error["code"]
                    error_message = first_error["message"]
                    
                    if error_code == 139: return True
                    else: raise RuntimeError(f"X API Error ({error_code}): {error_message}")
                
                success = html_data.get("data", {}).get("favorite_tweet", "")
                return success == "Done"

        except error.HTTPError as e:
            print(f"HTTP Error Status: {e.code}")
            error_response = e.read().decode("utf-8")
            print("Server Response:", error_response)
