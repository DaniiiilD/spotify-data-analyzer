import requests
import base64
import json
import pandas as pd
import redis
import time
import os

CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')

if not CLIENT_ID or not CLIENT_SECRET:
    print('Нет ключей API! Проверь файл .env')
    exit()

redis_host = os.getenv('REDIS_HOST', 'localhost')

try:
    cache = redis.Redis(
        host=redis_host,
        port=6379, 
        decode_responses=True
    )
    cache.ping() 
    print(f"Redis успешно подключен к: {redis_host}")
except Exception as e:
    print(f"Не удалось подключиться к Redis: {e}")
    print(" Буду работать напрямую с API.")
    cache = None

def get_data_with_cache(key, func, *args):
    
    if cache is None:
        return func(*args)
    
    cached_val = cache.get(key)
    
    if cached_val:
        print(f"[КЭШ] Данные найдены: {key}")
        return json.loads(cached_val) 
    
    print(f"[API] Запрос к Spotify: {key}")
    data = func(*args)
    
    if data: 
        cache.set(key, json.dumps(data), ex=3600)
        
    return data

def get_token():
    """
    Функция получает Access Token от Spotify.
    Документация: https://developer.spotify.com/documentation/general/guides/authorization/client-credentials/
    """
    auth_string = CLIENT_ID + ":" + CLIENT_SECRET
    auth_bytes = auth_string.encode("utf-8")
    auth_base64 = str(base64.b64encode(auth_bytes), "utf-8")
    
    url = "https://accounts.spotify.com/api/token"
    
    headers = {
        "Authorization" : "Basic " + auth_base64,
        "Content-Type" : "application/x-www-form-urlencoded"
    }
    
    data = {"grant_type": "client_credentials"}
    
    result = requests.post(url, headers=headers, data=data)
    
    try:
        json_result = result.json()
        return json_result["access_token"]
    except Exception as e:
        print("ОШИБКА ПОЛУЧЕНИЯ ТОКЕНА!")
        print(f"Статус код: {result.status_code}")
        print(f"Ответ сервера: {result.text}")
        raise e

def search_artist(token, artist_name):
    """
    Ищет артиста по имени.
    """
    url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": "Bearer " + token}
    query = f"?q={artist_name}&type=artist&limit=1"
    query_url = url + query
    
    result = requests.get(query_url, headers=headers)
    return result.json()

    
def get_albums(token, artist_id):
    """
    получает список альбомов артиста
    """
    url = f"https://api.spotify.com/v1/artists/{artist_id}/albums"
    headers = {"Authorization" : "Bearer " + token}
    params = {
        "include_groups": "album",
        "limit": 50
        }
    result = requests.get(url, headers=headers, params=params)
    return result.json()

def get_albums_tracks(token, album_id):
    url = f"https://api.spotify.com/v1/albums/{album_id}/tracks"
    headers = {"Authorization" : "Bearer " + token}
    params = {"limit": 50}
    
    result = requests.get(url, headers=headers, params=params)
    return result.json()
    
    
def get_tracks_full_info(token, ids_string):
    url = f'https://api.spotify.com/v1/tracks'
    headers = {"Authorization" : "Bearer " + token}
    params = {"ids": ids_string}
    
    result = requests.get(url, headers=headers, params=params)
    return result.json()

if __name__ == '__main__':
    
    start_time = time.time()
    
    token = get_token()
    
    artist_name = "Kendrick Lamar"
    artist = get_data_with_cache(f"artist_{artist_name}", search_artist, token, artist_name)
    artist_id = artist['artists']['items'][0]['id']
    
    albums = get_data_with_cache(f"albums_{artist_id}", get_albums, token, artist_id)
    
    all_tracks = []
    print(f"---Альбомы {artist_id}---")
    for album in albums['items']:
        album_name = album['name']
        album_id = album['id']
        
        print(f"обрабатываю альбом: {album_name}")
        
        tracks_data = get_data_with_cache(f"album_tracks_{album_id}", get_albums_tracks, token, album_id)
        
        for track in tracks_data['items']:
            track['album_name'] = album_name
            track['release_date'] = album['release_date']
        all_tracks.extend(tracks_data['items'])
        
    print (f'\nВсего найдено терков: {len(all_tracks)}')
    for track in all_tracks[:5]:
        print(f"- {track['name']}")
        
    track_ids = []
    for track in all_tracks:
        track_ids.append(track['id'])


    full_track_list = []
    batch_size = 50
    
    for i in range (0, len(track_ids), batch_size):
        batch_ids = track_ids[i : i + batch_size]
        ids_string = ','.join(batch_ids)
        print(f'Качаю подробную инфу: треки с {i} по {i + len(batch_ids)}')
        
        result = get_data_with_cache(f"full_info_{i}", get_tracks_full_info, token, ids_string)
        
        if 'tracks' in result:
            full_track_list.extend(result['tracks'])
            
        else:
            print('Ошибка при скачивании пачки:', result)
            
    print(f'Всего скачано полных данных: {len(full_track_list)}')
    
    
    if len(full_track_list) > 0:
        df = pd.DataFrame(full_track_list)
        df['album_name'] = df['album'].apply(lambda x: x['name'])
        df['release_date'] = df['album'].apply(lambda x: x['release_date'])
        df_clean = df[['name', 'popularity', 'duration_ms', 'explicit', 'album_name', 'release_date']].copy()
        df_clean['duration_min'] = df_clean['duration_ms'] / 1000 / 60
    
        df_clean.to_csv('tracks.csv', index=False)
        print("Данные сохранены в tracks.csv")
    
        end_time = time.time()
        print(f"Время выполнения: {round(end_time - start_time, 2)} сек.")

    else:
        print('Не удалось скачать данные треков')