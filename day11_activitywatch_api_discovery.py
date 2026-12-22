import json
import socket
import requests
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

# ActivityWatch local API URL
BASE_URL = "http://localhost:5600/api/0"


# Function to send GET requests
def get_api_data(endpoint, params=None):
    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        params=params,
        timeout=10
    )

    response.raise_for_status()
    return response.json()


# Function to list all buckets
def list_buckets():
    buckets = get_api_data("buckets/")

    print("\nAVAILABLE BUCKETS")
    print("-" * 50)

    for bucket_id, details in buckets.items():
        print("Bucket ID:", bucket_id)
        print("Type:", details.get("type"))
        print("Client:", details.get("client"))
        print("Hostname:", details.get("hostname"))
        print("-" * 50)

    print("Total buckets:", len(buckets))
    return buckets


# Function to identify watcher buckets
def find_bucket(buckets, prefix):
    matches = [
        bucket_id
        for bucket_id in buckets
        if bucket_id.startswith(prefix)
    ]

    for bucket_id in matches:
        hostname = buckets[bucket_id].get("hostname", "")

        if hostname.lower() == socket.gethostname().lower():
            return bucket_id

    if len(matches) == 1:
        return matches[0]

    if len(matches) > 1:
        raise ValueError(
            f"Multiple buckets found for {prefix}. "
            "Select the correct local bucket manually."
        )

    return None


# Function to retrieve sample events
def get_events(bucket_id, limit=5):
    endpoint = f"buckets/{quote(bucket_id, safe='')}/events"

    return get_api_data(
        endpoint,
        params={"limit": limit}
    )


# Function to retrieve events by time range
def get_events_by_time(bucket_id):
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(hours=1)

    endpoint = f"buckets/{quote(bucket_id, safe='')}/events"

    params = {
        "start": start_time.isoformat(),
        "end": end_time.isoformat(),
        "limit": 10
    }

    return get_api_data(endpoint, params)


# Function to display JSON output
def display_events(events):
    if not events:
        print("No events available. Try again later.")
        return

    print(json.dumps(events, indent=4))


# Main execution
def main():
    print("=" * 50)
    print("DAY 11 - ACTIVITYWATCH API DISCOVERY")
    print("=" * 50)

    try:
        # Step 1: List all available buckets
        buckets = list_buckets()

        # Step 2: Identify window watcher
        window_bucket = find_bucket(
            buckets,
            "aw-watcher-window_"
        )

        # Step 3: Identify AFK watcher
        afk_bucket = find_bucket(
            buckets,
            "aw-watcher-afk_"
        )

        print("\nIDENTIFIED WATCHERS")
        print("Window Bucket:", window_bucket)
        print("AFK Bucket:", afk_bucket)

        if not window_bucket or not afk_bucket:
            print("\nMissing required watcher bucket.")
            print("Check ActivityWatch tray services.")
            return

        # Step 4: Retrieve window events
        print("\nWINDOW WATCHER SAMPLE EVENTS")

        window_events = get_events(window_bucket)
        display_events(window_events)

        # Step 5: Retrieve AFK events
        print("\nAFK WATCHER SAMPLE EVENTS")

        afk_events = get_events(afk_bucket)
        display_events(afk_events)

        # Step 6: Retrieve time-range events
        print("\nWINDOW EVENTS FROM LAST ONE HOUR")

        time_events = get_events_by_time(window_bucket)
        display_events(time_events)

        # Step 7: Display execution summary
        print("\nEXECUTION SUMMARY")
        print("-" * 50)

        print("API Connection: SUCCESS")
        print("Bucket Discovery: SUCCESS")
        print("Window Events Retrieved:", len(window_events))
        print("AFK Events Retrieved:", len(afk_events))
        print("Time Range Events Retrieved:", len(time_events))

        if window_events and afk_events and time_events:
            print("Day 11 API Discovery: SUCCESS")
        else:
            print("Day 11 API Discovery: SAMPLE DATA PENDING")

    except requests.exceptions.ConnectionError:
        print("ERROR: Unable to connect to ActivityWatch.")
        print("Please start ActivityWatch and try again.")

    except requests.exceptions.Timeout:
        print("ERROR: API request timed out.")

    except requests.exceptions.HTTPError as error:
        print("HTTP ERROR:", error)

    except Exception as error:
        print("ERROR:", error)


if __name__ == "__main__":
    main()