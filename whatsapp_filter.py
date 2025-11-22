import os
import glob
import re
import sys
from datetime import datetime, timedelta

def parse_whatsapp_date(timestamp_line):
    """
    Parses the WhatsApp timestamp string into a datetime object.
    Format: "YYYY/MM/DD, HH:MM [am/pm] - [Sender Name/Number]: "
    """
    try:
        # Use regex to find the end of the time/date part (before the sender name)
        match = re.search(r'^\d{4}/\d{2}/\d{2}, \s*\d{1,2}:\d{2}\s[ap]m', timestamp_line)
        if match:
            date_time_str = match.group(0).strip()
            # Parsing the matched string: %I is 12-hour, %p is AM/PM
            return datetime.strptime(date_time_str, '%Y/%m/%d, %I:%M %p')
    except ValueError:
        pass
    return None

def main():
    # ---------------------------------------------------------
    # CONFIGURATION & ARGUMENT CHECK (NO INTERACTIVE MENU)
    # ---------------------------------------------------------
    
    # Check for the required command-line argument (number of days)
    if len(sys.argv) < 2:
        sys.stderr.write("ERROR: Please specify the number of days for the report.\n")
        sys.stderr.write("Usage: python whatsapp_filter.py [NUMBER_OF_DAYS]\n")
        sys.stderr.write("Example: python whatsapp_filter.py 7 (for 7 days)\n")
        return

    try:
        # Get the number of days from the command line (sys.argv[1])
        time_delta_days = int(sys.argv[1])
        if time_delta_days <= 0:
            raise ValueError
    except ValueError:
        sys.stderr.write(f"ERROR: Invalid number of days provided: '{sys.argv[1]}'. Must be a positive integer.\n")
        return

    # Keywords that MUST be present to keep the message (Signal)
    KEEP_KEYWORDS = ["incident", "report", "summary", "prattjullian"]

    # Keywords that cause immediate removal if present (Noise)
    NOISE_MARKERS = ["<media omitted>", "all in order on site", "hand over the ff equipment"]

    # Regex pattern to identify the start of a message
    TIMESTAMP_PATTERN = re.compile(r'^\d{4}/\d{2}/\d{2}, \d{1,2}:\d{2}\s[ap]m\s-\s.*?:')

    # ---------------------------------------------------------
    # DYNAMIC TIMEFRAME CALCULATION
    # ---------------------------------------------------------
    time_delta = timedelta(days=time_delta_days)
    end_date = datetime.now()
    start_date = end_date - time_delta

    # Print status updates to the terminal (stderr)
    print(f"\n--- GENERATING REPORT FOR LAST {time_delta_days} DAYS ---", file=sys.stderr)
    print(f"Filtering messages from: {start_date.strftime('%Y/%m/%d %H:%M')}", file=sys.stderr)
    print(f"To: {end_date.strftime('%Y/%m/%d %H:%M')}\n", file=sys.stderr)

    # ---------------------------------------------------------
    # AGGREGATION AND FILTERING LOGIC
    # ---------------------------------------------------------
    
    files = glob.glob("*.txt")
    
    # Filter out output files we create to avoid reading them recursively
    files = [f for f in files if not f.startswith('filtered_')]
    
    if not files:
        print("No .txt chat files found in the current directory.", file=sys.stderr)
        return

    aggregated_messages = []
    current_message_buffer = []

    print(f"Processing {len(files)} files...", file=sys.stderr)

    for file_path in files:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                for line in f:
                    if TIMESTAMP_PATTERN.match(line):
                        if current_message_buffer:
                            process_buffer(current_message_buffer, aggregated_messages, 
                                           KEEP_KEYWORDS, NOISE_MARKERS, start_date, end_date)
                        current_message_buffer = [line]
                    else:
                        if current_message_buffer:
                            current_message_buffer.append(line)
                            
                if current_message_buffer:
                    process_buffer(current_message_buffer, aggregated_messages, 
                                   KEEP_KEYWORDS, NOISE_MARKERS, start_date, end_date)
                    current_message_buffer = []

        except Exception as e:
            print(f"Error reading file {file_path}: {e}", file=sys.stderr)
            
    # ---------------------------------------------------------
    # FINAL OUTPUT TO STDOUT (for redirection)
    # ---------------------------------------------------------
    
    # Print status update to the terminal (stderr)
    print(f"\n--- SUCCESSFULLY FILTERED {len(aggregated_messages)} HIGH-SIGNAL MESSAGES ---", file=sys.stderr)
    
    # Print all final messages to stdout (this is what gets saved to the file)
    for msg in aggregated_messages:
        print(msg.strip())
        print("-" * 60) # Separator line

def process_buffer(buffer, valid_list, keep_words, noise_words, start_dt, end_dt):
    """
    Applies date and content filtering logic.
    """
    full_message = "".join(buffer)
    lower_message = full_message.lower()

    # 0. DATE FILTERING
    message_dt = parse_whatsapp_date(buffer[0])
    
    # Discard if date is unparsable or outside the range
    if message_dt is None or not (start_dt <= message_dt <= end_dt):
        return

    # 1. CONTENT FILTERING (Noise)
    for noise in noise_words:
        if noise.lower() in lower_message:
            return # Discard

    # 2. CONTENT FILTERING (Signal)
    for keep in keep_words:
        if keep.lower() in lower_message:
            valid_list.append(full_message)
            return # Keep

if __name__ == "__main__":
    # Set the encoding for the output stream immediately for stability
    if sys.platform == 'win32':
        # On Windows, need to explicitly set encoding to handle special characters
        sys.stdout.reconfigure(encoding='utf-8')
    main()