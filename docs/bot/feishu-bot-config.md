# Feishu Notification Configuration Guide

This document resolves only two common needs:

1. Pushing analysis results to a Feishu group
2. Avoiding mixing up the Feishu App mode, App Bot active push, and Group Bot Webhook mode

## Distinguish Between the Two Modes First

### Mode 1: Group Bot Webhook Push

Applicable scenarios:
- You only want to push analysis reports to a Feishu group
- No need to handle Feishu message callbacks
- No need for Stream Bot

This is also the most recommended and easiest way to implement Feishu notifications in this project.

Variables that need to be configured:

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
# Fill in as needed
FEISHU_WEBHOOK_SECRET=your_sign_secret
FEISHU_WEBHOOK_KEYWORD=Stock Daily
```

### Mode 2: Feishu App / App Bot / Stream Bot / Cloud Docs

Applicable scenarios:
- You want to use the Feishu App Bot to actively push notifications to specified groups or users
- You want to implement interactive Feishu app bots
- You want to enable Stream mode
- You want to use Feishu Cloud Document capabilities

Related variables:

```env
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
# Required for App Bot active push
FEISHU_CHAT_ID=oc_xxx
# Set open_id for private chat; default chat_id for group chat
FEISHU_RECEIVE_ID_TYPE=chat_id
# Enabled only for event subscription / Stream Bot
FEISHU_STREAM_ENABLED=true
```

Note:
- `FEISHU_APP_ID` / `FEISHU_APP_SECRET` will not directly enable Group Webhook pushing
- For simple group notifications, prioritize configuring `FEISHU_WEBHOOK_URL`
- When not using Webhook, App Bot active push must have `FEISHU_APP_ID`, `FEISHU_APP_SECRET`, and `FEISHU_CHAT_ID` configured at the same time
- `FEISHU_STREAM_ENABLED` only represents event subscription / Stream Bot, and is not involved in determining whether active notification configuration is complete
- If you are building an App Bot / Stream Bot, you can refer directly to the original workflow screenshots retained at the end of the text
- The App Bot sending path reuses the existing `lark-oapi>=1.0.0` in `requirements.txt`. Standard installation uses `pip install -r requirements.txt`; reference: [Feishu message create OpenAPI](https://open.feishu.cn/document/server-docs/im-v1/message/create), [lark-oapi PyPI](https://pypi.org/project/lark-oapi/), and [SDK repo](https://github.com/larksuite/oapi-sdk-python)

## Correct Configuration Steps for Webhook Push

### 1. Create a Custom Bot in the Feishu Group

The path is usually:
- Group Chat
- Group Settings
- Group Bots
- Add Bot
- Custom Bot

Once completed, copy the Webhook URL provided by the bot.

Example:

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### 2. Check Bot Security Settings

Feishu group bots usually have three types of security restrictions:

1. No security settings added
2. "Keyword" enabled
3. "Signature Verification" enabled

If your bot has extra security items enabled, they must also be configured on the project side, otherwise the request will be rejected by Feishu.

#### Keyword Enabled

Write the same keyword configured in Feishu to:

```env
FEISHU_WEBHOOK_KEYWORD=Stock Daily
```

The project will automatically prepend this keyword to each Feishu message, so you do not need to manually modify the report templates.

#### Signature Verification Enabled

Write the secret displayed in Feishu to:

```env
FEISHU_WEBHOOK_SECRET=your_sign_secret
```

The project will automatically add `timestamp` and `sign` to each message as required by Feishu.

### 3. Start and Verify

As long as `FEISHU_WEBHOOK_URL` is configured, notification delivery will go through the Webhook channel.

If you also filled in:

```env
FEISHU_APP_ID=...
FEISHU_APP_SECRET=...
```

It will not affect the Webhook push; but they cannot replace `FEISHU_WEBHOOK_URL` by themselves.

If Webhook is not configured, you can also use App Bot active push:

```env
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_CHAT_ID=oc_xxx
FEISHU_RECEIVE_ID_TYPE=chat_id
```

At this time, `FEISHU_STREAM_ENABLED` does not need to be enabled; it is only used for event subscription / Stream Bot.

### 4. Configure Webhook Trigger in Feishu Automation

If you consume the card messages pushed by this project in the Feishu automation workflow, please configure as follows:

1. When creating a Webhook trigger, fill in the following JSON for the **Parameters** (`content` can retain placeholders as needed):

```json
{
  "msg_type": "interactive",
  "card": {
    "config": { "wide_screen_mode": true },
    "elements": [
      {
        "tag": "div",
        "text": {
          "tag": "lark_md",
          "content": "..."
        }
      }
    ],
    "header": {
      "title": {
        "tag": "plain_text",
        "content": "A-Share Intelligent Analysis Report"
      }
    }
  }
}
```

2. In the **Action/Message Content** section, do not manually enter plain text; click the plus sign, select **Webhook Trigger**, and map to:

`card.elements[0].text.content`

![img_11.png](img_11.png)

## Most Common Failure Reasons

### 1. Only `FEISHU_APP_ID` / `FEISHU_APP_SECRET` filled in

Symptoms:
- You feel that "Feishu is already configured"
- In reality, group notifications are not received at all

Reason:
- These two variables are only application credentials; active push also requires `FEISHU_CHAT_ID`, and group Webhook push requires `FEISHU_WEBHOOK_URL`

Correct approach:
- Simple group push: Add `FEISHU_WEBHOOK_URL`
- App Bot active push: Add `FEISHU_CHAT_ID`, and confirm the app has message sending permissions and the bot is in the target group

### 2. Feishu bot has keyword enabled, but local `FEISHU_WEBHOOK_KEYWORD` is not configured

Symptoms:
- Other apps can send successfully
- This project cannot send, or Feishu directly returns verification failure

Correct approach:
- Fill in the keyword from the Feishu bot security settings exactly into `FEISHU_WEBHOOK_KEYWORD`

### 3. Feishu bot has signature verification enabled, but local `FEISHU_WEBHOOK_SECRET` is not configured

Symptoms:
- Webhook URL looks fine
- But Feishu returns signature-related errors

Correct approach:
- Fill in the bot secret into `FEISHU_WEBHOOK_SECRET`

### 4. The bot is not in the target group, or lacks message-sending permissions

Check:
- Whether the bot has actually been added to the target group
- Whether the group administrator has restricted the bot from sending messages

### 5. IP whitelist is configured on the Feishu side

If you run on a cloud server, Docker, or GitHub Actions, the outbound IP may differ from your local IP.

Check:
- Whether the Feishu bot has IP whitelisting enabled
- Whether the outbound IP of the current running environment is in the whitelist

## Recommended Minimum Usable Configuration

### No Extra Security Restrictions

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
```

### Keyword Enabled

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
FEISHU_WEBHOOK_KEYWORD=Stock Daily
```

### Signature Verification Enabled

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
FEISHU_WEBHOOK_SECRET=your_sign_secret
```

### Both Keyword and Signature Enabled

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
FEISHU_WEBHOOK_SECRET=your_sign_secret
FEISHU_WEBHOOK_KEYWORD=Stock Daily
```

## Recommended Troubleshooting Sequence

1. First confirm whether you need "Group Webhook Push" or "App / Stream Bot"
2. For simple group push, first make sure `FEISHU_WEBHOOK_URL` is configured
3. When using App Bot active push instead of Webhook, confirm that all three items `FEISHU_APP_ID` / `FEISHU_APP_SECRET` / `FEISHU_CHAT_ID` are complete
4. Go back to Feishu bot security settings, and check if keywords or signatures are enabled
5. If enabled, fill in `FEISHU_WEBHOOK_KEYWORD` / `FEISHU_WEBHOOK_SECRET`
6. Finally, check if the bot is in the group, has permissions, and doesn't hit the IP whitelist

## Appendix: App / Stream Bot Original Workflow Screenshots Reference

If you are not simply performing group Webhook push, but instead need to continue configuring Feishu apps, long connection bots, or cloud documents, you can refer to the following set of original screenshots.

### 1. Create Application

https://open.feishu.cn/document/develop-an-echo-bot/introduction

![img_6.png](img_6.png)

![img_8.png](img_8.png)

### 2. Obtain Credentials

![img_7.png](img_7.png)

### 3. Publish Application

![img_5.png](img_5.png)

### 4. Open Application in Feishu

![img_9.png](img_9.png)

### 5. Message Interaction

![img_10.png](img_10.png)
