
import os
import pytesseract
from PIL import Image
from django.shortcuts import render
from .models import Prescription
from store.models import Medicine 

from openai import OpenAI
from django.http import JsonResponse

from fuzzywuzzy import fuzz

pytesseract.pytesseract.tesseract_cmd=r'C:\Program Files\Tesseract-OCR\tesseract.exe'


from google import genai



def chatbot(request):

    message = request.GET.get("message")

    if not message:
        return JsonResponse({
            "reply": "Please enter a message."
        })

    try:

        client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=message
        )

        return JsonResponse({
            "reply": response.text
        })

    except Exception as e:

        return JsonResponse({
            "reply": str(e)
        })





def upload_prescription(request):

    matched_medicines = []

    if request.method == 'POST':

        image = request.FILES.get('image')

        prescription = Prescription.objects.create(
            user=request.user,
            image=image
        )

        
        img = Image.open(prescription.image.path)

        extracted_text = pytesseract.image_to_string(img).lower()

        store_medicines = Medicine.objects.all()

       
        for medicine in store_medicines:

            score = fuzz.partial_ratio(
                medicine.name.lower(),
                extracted_text
            )

            if score > 80:
                matched_medicines.append(medicine)

        return render(request, 'prescription_result.html', {
            'medicines': matched_medicines
        })

    return render(request, 'upload_prescription.html')


