from slack_bolt import App
from slack_bolt.adapter.flask import SlackRequestHandler
from flask import Flask, request
from config import settings
from strategies.arbitrage import calculate_calendar_spread, calculate_cash_future_arbitrage

# Initialize Flask app
flask_app = Flask(__name__)

# Initialize Slack app
app = App(
    token=settings.SLACK_BOT_TOKEN,
    signing_secret=settings.SLACK_SIGNING_SECRET
)

# Handle /arbitrage command
@app.command("/arbitrage")
def handle_arbitrage_command(ack, body, say):
    ack()
    say(
        text="Which type of arbitrage would you like to calculate?",
        blocks=[
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Calendar Spread"
                        },
                        "action_id": "calendar_spread"
                    },
                    {
                        "type": "button",
                        "text": {
                            "type": "plain_text",
                            "text": "Cash Future Arbitrage"
                        },
                        "action_id": "cash_future_arbitrage"
                    }
                ]
            }
        ],
        channel=body['channel_id']
    )

# Handle button clicks
@app.action("calendar_spread")
def handle_calendar_spread_action(ack, body, say):
    ack()
    arbitrage_opportunities = calculate_calendar_spread()
    
    if arbitrage_opportunities:
        message = "Calendar Spread Arbitrage Opportunities:\n"
        message += "Strategy: Buy current month futures and sell next month futures.\n\n"
        for opp in arbitrage_opportunities:
            message += f"{opp['symbol']}: {opp['percentage_diff']:.2f}%\n"
        say(text=message, channel=body['channel']['id'])
    else:
        say(text="No calendar spread arbitrage opportunities found.", channel=body['channel']['id'])

@app.action("cash_future_arbitrage")
def handle_cash_future_arbitrage_action(ack, body, say):
    ack()
    arbitrage_opportunities = calculate_cash_future_arbitrage()
    
    if arbitrage_opportunities:
        message = "Cash Future Arbitrage Opportunities:\n"
        message += "Strategy: Buy the stock and sell the near month future.\n\n"
        for opp in arbitrage_opportunities:
            message += f"{opp['symbol']}: {opp['percentage_diff']:.2f}%\n"
        say(text=message, channel=body['channel']['id'])
    else:
        say(text="No cash future arbitrage opportunities found.", channel=body['channel']['id'])

# Handle Slack events
@flask_app.route("/slack/events", methods=["POST"])
def slack_events():
    return SlackRequestHandler(app).handle(request)

# Start the app
def start_chatbot():
    flask_app.run(port=3000)

