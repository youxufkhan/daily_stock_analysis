# DingTalk Enterprise Bot Configuration

## DingTalk Bot
To receive messages, the DingTalk bot needs to use the Enterprise Bot capability:
https://open.dingtalk.com/document/dingstart/configure-the-robot-application

Receiving messages is split into `HTTP Mode` (requires a public IP/domain address) and `Stream Mode`. Using `Stream Mode` is recommended.

Steps to create an application: https://open.dingtalk.com/document/dingstart/create-application

Application Development > Internal Enterprise Application > DingTalk Application > Create Application > Add Application Capability > Bot

### Add Bot

![img.png](add-dingding-bot.png)

### Configure Bot to Use Stream Mode

![configbot.png](configbot.png)

### Get Application Credentials
![img.png](appkey.png)

### Configure DingTalk Credentials
Configure the DingTalk application credentials in the configuration file:
![img.png](envconfig.png)

### Publish Application
![img.png](img.png)

![img.png](group.png)

![img.png](add-group-bot.png)

### Scroll down to see the added Enterprise Bot
![img_1.png](img_1.png)

### Test Bot Commands
![img_3.png](img_3.png)