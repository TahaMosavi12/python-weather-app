# ==================================================
# وارد کردن کتابخانه‌های مورد نیاز
# ==================================================

from mcp.server.fastmcp import FastMCP
import requests

# ==================================================
# ساخت MCP Server
# ==================================================

# ایجاد سرور با نام Weather
mcp = FastMCP("Weather")

# ==================================================
# لیست ذخیره تاریخچه جستجوها
# ==================================================

search_history = []

# ==================================================
# تابع ذخیره تاریخچه
# ==================================================

def save_history(city, result):

    search_history.append(
        {
            "city": city,
            "result": result
        }
    )

# ==================================================
# Tool اول
# جستجوی شهر و دریافت مختصات
# ==================================================

@mcp.tool()
def search_city(city: str):
    """
    جستجوی شهر و دریافت مختصات
    """

    # آدرس API جستجوی شهر
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={city}&count=1"
    )
        # ارسال درخواست به API
    response = requests.get(url)

    # تبدیل پاسخ به JSON
    data = response.json()

    # اگر شهری پیدا نشد
    if "results" not in data:
        return {
            "error": "City not found"
        }

    # اولین نتیجه
    city_data = data["results"][0]

    # ساخت خروجی
    result = {
        "city": city_data["name"],
        "country": city_data["country"],
        "latitude": city_data["latitude"],
        "longitude": city_data["longitude"]
    }

    # ذخیره در تاریخچه
    save_history(city, result)

    # برگرداندن نتیجه
    return result


# ==================================================
# Tool دوم
# دریافت وضعیت آب‌وهوا با مختصات
# ==================================================

@mcp.tool()
def get_weather_by_coordinates(
    latitude: float,
    longitude: float
):
    """
    دریافت وضعیت آب‌وهوا با مختصات
    """

    # آدرس API آب‌وهوا
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&current_weather=true"
    )
        # ارسال درخواست به API
    response = requests.get(url)

    # تبدیل پاسخ به JSON
    data = response.json()

    # دریافت اطلاعات آب‌وهوا
    weather = data["current_weather"]

    # ساخت خروجی
    result = {
        "latitude": latitude,
        "longitude": longitude,
        "temperature": weather["temperature"],
        "wind_speed": weather["windspeed"]
    }

    # برگرداندن نتیجه
    return result


# ==================================================
# Tool سوم
# دریافت آب‌وهوای شهر
# ==================================================

@mcp.tool()
def get_city_weather(city: str):
    """
    دریافت آب‌وهوای یک شهر
    """

    # ابتدا مختصات شهر را پیدا می‌کنیم
    city_info = search_city(city)

    # اگر شهر پیدا نشد
    if "error" in city_info:
        return city_info

    # سپس آب‌وهوا را دریافت می‌کنیم
    weather = get_weather_by_coordinates(
        city_info["latitude"],
        city_info["longitude"]
    )

    # خروجی نهایی
    return {
    "city": city_info["city"],
    "country": city_info["country"],
    "latitude": city_info["latitude"],
    "longitude": city_info["longitude"],
    "temperature": weather["temperature"],
    "wind_speed": weather["wind_speed"]
    }


# ==================================================
# Tool چهارم
# نمایش تاریخچه جستجوها
# ==================================================

@mcp.tool()
def get_search_history():
    """
    نمایش تاریخچه جستجوها
    """

    return search_history


# ==================================================
# Tool پنجم
# پاک کردن تاریخچه جستجوها
# ==================================================

@mcp.tool()
def clear_search_history():
    """
    پاک کردن تاریخچه جستجوها
    """

    search_history.clear()

    return {
        "message": "Search history cleared successfully."
    }


# ==================================================
# اجرای MCP Server
# ==================================================

if __name__ == "__main__":
    print("Weather MCP Server is running...")
    mcp.run()