import csv
import requests

BASE_URL = "https://jsonplaceholder.typicode.com/posts/"

# [DDT 구현] 테스트할 ID 목록에 정상 케이스와 예외 케이스(9999)를 함께 구성
test_post_ids = [1, 2, 3, 4, 5, 9999]
results = []

print("--- API Automated QA Test Start ---")

for post_id in test_post_ids:
    # 기본값 설정 (에러 발생 대비 및 데이터 유실 방지)
    status_code = "N/A"
    response_time = 0.0
    result = "FAIL"
    failure_reason = ""  # 실패 원인 기록용 필드

    try:
        # API 요청 (타임아웃 5초 설정으로 무한 대기 방지)
        response = requests.get(BASE_URL + str(post_id), timeout=5)
        
        # 정밀한 응답 시간(초 단위) 측정 및 상태 코드 추출
        response_time = round(response.elapsed.total_seconds(), 3)
        status_code = response.status_code

        # [시나리오별 자가 검증(Assertion) 로직]
        if post_id == 9999:
            # 예외 케이스: 404 Not Found를 정확히 반환해야 PASS
            if status_code == 404:
                result = "PASS"
            else:
                result = "FAIL"
                failure_reason = f"Expected 404, but got {status_code}"
        else:
            # 정상 케이스: 200 OK 및 데이터 정합성 검증
            if status_code == 200:
                response_data = response.json()
                # 응답 데이터 내 Key 존재 여부 및 요청한 ID와 일치하는지 무결성 검증
                if "id" in response_data and response_data["id"] == post_id:
                    result = "PASS"
                else:
                    result = "FAIL"
                    failure_reason = "Data mismatch or missing 'id' key"
            else:
                result = "FAIL"
                failure_reason = f"Expected 200, but got {status_code}"

    except requests.exceptions.RequestException as e:
        # 네트워크 단절, 타임아웃 등 예외 발생 시 스크립트 중단을 방지하는 예외 처리
        print(f"[ERROR] Post {post_id} 요청 중 오류 발생: {e}")
        result = "FAIL"
        failure_reason = "Network/Timeout Error"

    # 결과 데이터 적재
    results.append([post_id, status_code, response_time, result, failure_reason])

    # 터미널 실시간 출력 (가독성 확보)
    log_msg = f"Post {post_id:04d} | Status: {status_code} | Time: {response_time:.3f}s | [{result}]"
    if failure_reason:
        log_msg += f" - Reason: {failure_reason}"
    print(log_msg)

# CSV 리포트 생성 (utf-8-sig 인코딩으로 Excel 깨짐 방지)
with open("api_test_report.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    
    # 헤더 및 검증 결과 작성
    writer.writerow(["PostID", "StatusCode", "ResponseTime", "Result", "FailureReason"])
    writer.writerows(results)

print("\n--- QA 자동화 리포트 생성 완료 (api_test_report.csv) ---")