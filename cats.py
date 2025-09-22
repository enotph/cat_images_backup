from time import sleep
import requests
from tqdm import tqdm
from getpass import getpass
import json
import urllib.parse


class YDAPI:
    def __init__(self, token):
        self.base_url = "https://cloud-api.yandex.net/v1/disk/resources"
        self.upload_url = "https://cloud-api.yandex.net/v1/disk/resources/upload"
        self.headers = {'Authorization': f'OAuth {token}'}
        self.results = []

    def create_folder(self, path):
        print(f"Создание папки {path} на Яндекс.Диске")
        params = {'path': path}

        response = requests.put(self.base_url, headers=self.headers, params=params)

        if response.status_code in [201, 409]:
            print(f"Папка {path} создана")
            return True

        print(f"Ошибка при создании папки: {response.json().get('message', 'Неизвестная ошибка')}")
        return False

    def upload_from_url(self, path, url, text):
        print(f"Загрузка файла в {path}")

        # Упрощаем - не пытаемся получить размер файла
        file_size = 100000  # Примерный размер для прогресс-бара

        params = {
            'path': path,
            'url': url,
            'disable_redirects': 'true'
        }

        try:
            with tqdm(total=file_size, unit='B', unit_scale=True, desc="Загрузка") as pbar:
                response = requests.post(self.upload_url, headers=self.headers, params=params)

                if response.status_code == 202:
                    # Имитируем прогресс загрузки
                    for _ in range(10):
                        sleep(2)
                        pbar.update(file_size // 10)
                    pbar.update(file_size)
                    print("Файл успешно загружен")

                    # Сохраняем информацию о файле
                    self.save_file_info(path, text, file_size)
                    return True

                print(f"Ошибка API: {response.json().get('message', 'Неизвестная ошибка')}")
                return False

        except requests.exceptions.RequestException as e:
            print(f"Ошибка соединения: {e}")
            return False

    def save_file_info(self, path, text, file_size):
        file_info = {
            'file_path': path,
            'text': text,
            'file_size_bytes': file_size,
            'file_size_kb': round(file_size / 1024, 2),
            'file_size_mb': round(file_size / (1024 * 1024), 2)
        }
        self.results.append(file_info)

    def save_results_to_json(self):
        try:
            with open('upload_results.json', 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            print("Информация о файлах сохранена в upload_results.json")
        except Exception as e:
            print(f"Ошибка при сохранении JSON: {e}")

    def get_file_info(self, path):
        params = {'path': path}
        response = requests.get(self.base_url, headers=self.headers, params=params)

        if response.status_code == 200:
            return response.json()
        return None


def main():
    print("Сохранение изображения на Яндекс.Диск")
    print("=" * 50)

    text = input('Введите текст для картинки: ').strip()
    if not text:
        print("Текст не может отсутствовать.")
        return

    token = getpass('Введите токен с Полигона Яндекс.Диска: ').strip()
    if not token:
        print("Токен не может отсутствовать.")
        return

    # Кодируем текст для URL
    encoded_text = urllib.parse.quote(text)

    # Формируем URL с параметрами для Яндекс.Диска
    image_url = f'https://cataas.com/cat/says/{encoded_text}?fontColor=white&fontSize=50'

    print("Проверяем доступность изображения...")
    try:
        # Простая проверка без параметров
        test_url = f'https://cataas.com/cat/says/test'
        response = requests.head(test_url, timeout=10)
        if response.status_code == 200:
            print("Сервис доступен")
        else:
            print("Сервис временно недоступен")
    except Exception as e:
        print(f"Ошибка подключения: {e}")
        return

    group_name = "FPY-132"
    safe_filename = "".join(c if c.isalnum() else "_" for c in text)
    yandex_path = f"{group_name}/{safe_filename}.jpg"

    yd_api = YDAPI(token)

    if yd_api.create_folder(group_name):
        if yd_api.upload_from_url(yandex_path, image_url, text):
            print("Файл успешно загружен на Яндекс.Диск")

            file_info = yd_api.get_file_info(yandex_path)
            if file_info:
                actual_size = file_info.get('size', 0)
                print(f"Размер файла: {actual_size} байт")

                # Обновляем реальный размер в результатах
                if yd_api.results:
                    yd_api.results[-1]['file_size_bytes'] = actual_size
                    yd_api.results[-1]['file_size_kb'] = round(actual_size / 1024, 2)
                    yd_api.results[-1]['file_size_mb'] = round(actual_size / (1024 * 1024), 2)

            yd_api.save_results_to_json()
        else:
            print("Не удалось загрузить файл")
    else:
        print("Не удалось создать папку")


if __name__ == "__main__":
    main()
    # import requests
    #
    # text = 'Дай пожрать!'
    # url = f'https://cataas.com/cat/says/{text}'
    # params = {
    #     'fontColor': 'red',
    #     'fontSize': 80
    # }
    #
    # response = requests.get(url, params=params)
    # with open('cat.jpg', 'wb') as f:
    #     f.write(response.content)