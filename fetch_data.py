import requests
import pandas as pd

def fetch_and_clean_data():
    # 1. API 요청 (연습용 데이터: 사용자 목록)
    url = "https://jsonplaceholder.typicode.com/users"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        # JSON 데이터를 판다스 데이터프레임으로 변환
        df = pd.DataFrame(data)
        print("--- 원본 데이터 샘플 ---")
        print(df[['id', 'name', 'email']].head(3))
    else:
        print("데이터를 가져오는 데 실패했습니다.")
        return

    # 2. 특정 파이썬 코드(클렌징 로직) 수행
    print("\n--- 데이터 클렌징 시작 ---")
    
    # (1) 필요한 컬럼만 선택
    cleaned_df = df[['id', 'name', 'username', 'email', 'phone']].copy()
    
    # (2) 데이터 변환: 이름(name)을 모두 대문자로 변경
    cleaned_df['name'] = cleaned_df['name'].str.upper()
    
    # (3) 데이터 정제: 전화번호에서 특수문자 제거하고 숫자만 남기기 (예시)
    cleaned_df['phone'] = cleaned_df['phone'].str.replace(r'\D', '', regex=True)
    
    # (4) 결측치 처리: 만약 이메일이 비어있다면 'N/A'로 채우기
    cleaned_df['email'] = cleaned_df['email'].fillna('N/A')
    
    # (5) 필터링: ID가 5 이하인 데이터만 추출 (특정 조건)
    cleaned_df = cleaned_df[cleaned_df['id'] <= 5]

    print("--- 클렌징 완료 데이터 ---")
    print(cleaned_df)
    
    # 3. 결과 저장 (CSV 파일로 저장)
    cleaned_df.to_csv("data/cleaned_users.csv", index=False)
    print("\n결과가 'data/cleaned_users.csv'로 저장되었습니다.")

if __name__ == "__main__":
    fetch_and_clean_data()