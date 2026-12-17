import csv, json, urllib.request, urllib.error

B = "https://jsonplaceholder.typicode.com"
D = {"title": "Test", "body": "Noi dung", "userId": 1}

def n(k): return lambda r: len(r) == k
def has(*k): return lambda r: set(k) <= r.keys()
def all_(k, v): return lambda r: len(r) > 0 and all(x[k] == v for x in r)
def eq(k, v): return lambda r: r[k] == v

# kiểm tra, method, url, body, status mong đợi, mô tả dữ liệu mong đợi, điều kiện
T = [
 ("Danh sách bài viết","GET","/posts",None,200,"100 bài",n(100)),
 ("Danh sách bình luận","GET","/comments",None,200,"500 bình luận",n(500)),
 ("Danh sách album","GET","/albums",None,200,"100 album",n(100)),
 ("Danh sách ảnh","GET","/photos",None,200,"5000 ảnh",n(5000)),
 ("Danh sách việc cần làm","GET","/todos",None,200,"200 việc",n(200)),
 ("Danh sách người dùng","GET","/users",None,200,"10 người",n(10)),
 ("Chi tiết bài viết","GET","/posts/1",None,200,"có userId, id, title, body",has("userId","id","title","body")),
 ("Bài cuối cùng","GET","/posts/100",None,200,"id = 100",eq("id",100)),
 ("Chi tiết người dùng","GET","/users/1",None,200,"username = Bret",eq("username","Bret")),
 ("Cấu trúc bình luận","GET","/comments/1",None,200,"có postId, name, email, body",has("postId","name","email","body")),
 ("Bình luận của bài","GET","/posts/1/comments",None,200,"5 bình luận",n(5)),
 ("Lọc bình luận theo bài","GET","/comments?postId=1",None,200,"mọi mục postId = 1",all_("postId",1)),
 ("Lọc bài theo người dùng","GET","/posts?userId=1",None,200,"mọi mục userId = 1",all_("userId",1)),
 ("Bài của người dùng","GET","/users/1/posts",None,200,"10 bài",n(10)),
 ("Ảnh trong album","GET","/albums/1/photos",None,200,"50 ảnh",n(50)),
 ("Việc đã xong","GET","/todos?completed=true",None,200,"mọi mục completed = true",all_("completed",True)),
 ("Giới hạn số bản ghi","GET","/posts?_limit=5",None,200,"5 bài",n(5)),
 ("Lọc không có kết quả","GET","/posts?userId=999",None,200,"mảng rỗng",n(0)),
 ("ID = 0","GET","/posts/0",None,404,"{}",n(0)),
 ("ID âm","GET","/posts/-1",None,404,"{}",n(0)),
 ("ID quá lớn","GET","/posts/9999",None,404,"{}",n(0)),
 ("ID là chữ","GET","/posts/abc",None,404,"{}",n(0)),
 ("Đường dẫn sai","GET","/khongtontai",None,404,"{}",n(0)),
 ("Tạo bài","POST","/posts",D,201,"có id mới",eq("id",101)),
 ("Tạo bài body rỗng","POST","/posts",{},201,"có id mới",eq("id",101)),
 ("POST vào một bài","POST","/posts/1",D,404,"{}",n(0)),
 ("Sửa toàn bộ bài","PUT","/posts/1",D,200,"title = Test",eq("title","Test")),
 ("Sửa một phần bài","PATCH","/posts/1",{"title":"Moi"},200,"title = Moi",eq("title","Moi")),
 ("Sửa bài không tồn tại","PUT","/posts/9999",D,404,"báo không tìm thấy",lambda r: True),
 ("Xoá bài không tồn tại","DELETE","/posts/9999",None,404,"báo không tìm thấy",lambda r: True),
]

with open("ket_qua_30.csv", "w", newline="", encoding="utf-8-sig") as f:
    out = csv.writer(f)
    out.writerow(["ID","Kiểm tra","Method","URL","Body","Kết quả mong đợi","Kết quả thực tế","Pass/Fail"])
    for i, (name, m, u, body, want, desc, check) in enumerate(T, 1):
        data = None if body is None else json.dumps(body)
        req = urllib.request.Request(B + u, method=m, data=data and data.encode(),
              headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
        ok = False
        try:
            try:
                res = urllib.request.urlopen(req, timeout=30)
            except urllib.error.HTTPError as e:
                res = e
            text = res.read().decode()
            actual = f"Status {res.status}: {' '.join(text.split())[:120]}"
            ok = res.status == want and check(json.loads(text))
        except Exception as e:
            actual = locals().get("actual") if isinstance(e, (KeyError, ValueError)) else f"Lỗi: {e}"
        result = "Pass" if ok else "Fail"
        out.writerow([f"TC{i:02}", name, m, u, data or "", f"Status {want}, {desc}", actual, result])
        print(f"TC{i:02}", result, name)
        actual = None
