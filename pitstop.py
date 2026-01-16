import si568cars
import base64
from openai import OpenAI
# Initialize the MQTT client
client = si568cars.CarController(carname='honk')

def pull_over():
    client.send_command("right", 1)
    client.send_command("left", 1)
    client.send_command("forward", 0.5)

def see_red():
    # Initialize OpenAI client
    client_ai = OpenAI(api_key="")
    try:
        photo = client.request_photo(client)
        with open("photo.jpg", "wb") as file:
            write = file.write(photo)
        data = base64.b64encode(photo).decode('utf-8')
        # was this before: aiclient.chat.completions
        response = client_ai.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text",
                         "text": "if this contains red return 1 else return 0, do not return anything else but the int"},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{data}",
                            },
                        },
                    ],
                }
            ],
            max_tokens=300,
        )
        print(response)
        message_content = response.choices[0].message.content
        print(message_content)
        if message_content == '1':
            return True
        return False

    except TimeoutError as e:
        print("Error:", e)

# Have car go in loops
for i in range(4):
    if i == 3:
        if see_red():
            pull_over()
            break
    client.send_command("forward", 2)
    client.send_command("left", 2.5)