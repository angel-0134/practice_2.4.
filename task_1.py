import tkinter as tk  # для окошек
from tkinter import messagebox  # сообщения об ошибках
import requests  # для интернета
from PIL import Image, ImageTk  # для картинок-иконок
import io  # чтобы картинку в памяти держать


# функция, которая запускается при нажатии кнопки
def get_weather():
    city = entry.get().strip()  # берём город из поля ввода

    if not city:
        messagebox.showwarning("Внимание!", "Введите название города, пожалуйста!")
        return

    # Находим координаты города (Open-Meteo требует широту/долготу)
    geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=ru"

    try:
        geo_response = requests.get(geocode_url, timeout=10)
        geo_response.raise_for_status()
        geo_data = geo_response.json()

        if "results" not in geo_data or len(geo_data["results"]) == 0:
            messagebox.showerror("Ошибка", f"Город '{city}' не найден. Попробуйте другое название!")
            return

        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]
        city_name = geo_data["results"][0]["name"]  # правильное имя города

        # Теперь берём погоду по координатам
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code&timezone=auto"

        weather_response = requests.get(weather_url, timeout=10)
        weather_response.raise_for_status()
        data = weather_response.json()

        temp = data["current"]["temperature_2m"]  # температура
        wmo_code = data["current"]["weather_code"]  # код погоды (WMO)

        # Превращаем WMO-код в описание и иконку OpenWeather (примерные соответствия)
        weather_map = {
            0: ("Ясно", "01d"),
            1: ("Преимущественно ясно", "02d"),
            2: ("Переменная облачность", "03d"),
            3: ("Пасмурно", "04d"),
            45: ("Туман", "50d"),
            48: ("Изморозь", "50d"),
            51: ("Моросящий дождь", "09d"),
            61: ("Дождь", "10d"),
            71: ("Снег", "13d"),
            80: ("Ливень", "09d"),
        }

        description, icon_code = weather_map.get(wmo_code, ("Неизвестно", "50d"))

        # Скачиваем иконку (как в OpenWeather)
        icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
        icon_response = requests.get(icon_url, timeout=10, stream=True)
        icon_response.raise_for_status()

        image_data = io.BytesIO(icon_response.content)
        pil_image = Image.open(image_data)
        photo = ImageTk.PhotoImage(pil_image)

        # Показываем
        icon_label.config(image=photo)
        icon_label.image = photo  # важно! без этого картинка исчезнет

        temp_label.config(text=f"Температура в {city_name}: {temp:.1f} °C")
        desc_label.config(text=f"Погода: {description}")

    except requests.exceptions.ConnectionError:
        messagebox.showerror("Ошибка", "Нет интернета! Проверь подключение.")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Что-то пошло не так:\n{str(e)}")


# окно
root = tk.Tk()
root.title("Погода в городе (без ключа)")
root.geometry("420x380")
root.resizable(False, False)

tk.Label(root, text="Введите город:", font=("Arial", 14)).pack(pady=15)

entry = tk.Entry(root, font=("Arial", 14), width=25, justify="center")
entry.pack(pady=5)

btn = tk.Button(root, text="Узнать погоду", font=("Arial", 14), bg="#4CAF50", fg="white",
                command=get_weather)
btn.pack(pady=15)

temp_label = tk.Label(root, text="Температура: -- °C", font=("Arial", 16, "bold"))
temp_label.pack(pady=10)

desc_label = tk.Label(root, text="Погода: --", font=("Arial", 12))
desc_label.pack(pady=5)

icon_label = tk.Label(root)
icon_label.pack(pady=10)

root.mainloop()
