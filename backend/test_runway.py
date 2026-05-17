import os
import io
import requests
from dotenv import load_dotenv
from runwayml import RunwayML

load_dotenv()

RUNWAYML_API_SECRET = os.getenv("RUNWAYML_API_SECRET")

def test_runway():
    if not RUNWAYML_API_SECRET:
        print("Error: RUNWAYML_API_SECRET not found in .env")
        return

    print("Testing Runway API...")
    client = RunwayML(api_key=RUNWAYML_API_SECRET)
    
    try:
        task = client.text_to_image.create(
            model='gen4_image',
            prompt_text='A futuristic city with flying cars and neon lights, high quality',
            ratio='1024:1024'
        )
        print(f"Task created: {task.id}. Waiting for completion...")
        
        task = task.wait_for_task_output()
        print("Task completed!")
        
        image_url = task.output[0]
        print(f"Image URL: {image_url}")
        
        # Download and save a snippet to verify
        # response = requests.get(image_url)
        # with open("test_runway_output.jpg", "wb") as f:
        #     f.write(response.content)
        # print("Test image saved to test_runway_output.jpg")
        
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    test_runway()
