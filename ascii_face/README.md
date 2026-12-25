# ASCII-лицо

Нужны Windows 10/11 x64, Python 3.14 (x64) и веб-камера.

## Установка (PowerShell в папке проекта)
    py -3.14 -m venv .venv
    .venv\Scripts\python -m pip install --upgrade pip
    .venv\Scripts\python -m pip install -r requirements.txt

## Запуск
    .venv\Scripts\python main.py

При первом запуске камеры нужен интернет: скачается модель face_landmarker.task.
Посмотрите прямо в камеру и нажмите «Калибровать».

Не ставьте дополнительно opencv-python: MediaPipe уже использует opencv-contrib-python.

## Если что-то не работает
- Камера: Параметры → Конфиденциальность → Камера, закройте Zoom/Discord.
- DLL load failed: установите Microsoft Visual C++ Redistributable x64.
- Низкий FPS: уменьшите окно.
