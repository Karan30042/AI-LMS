import os
from django.http import StreamingHttpResponse, HttpResponse
from wsgiref.util import FileWrapper

def range_stream(request, file_path):
    file_size = os.path.getsize(file_path)
    range_header = request.headers.get('Range', '').strip()

    if not range_header:
        response = HttpResponse(FileWrapper(open(file_path, 'rb')), content_type='video/mp4')
        response['Content-Length'] = file_size
        return response

    range_value = range_header.replace('bytes=', '')
    start, end = range_value.split('-')

    start = int(start)
    end = int(end) if end else file_size - 1

    length = end - start + 1

    file = open(file_path, 'rb')
    file.seek(start)

    response = StreamingHttpResponse(
        FileWrapper(file, blksize=8192),
        status=206,
        content_type='video/mp4'
    )

    response['Content-Length'] = str(length)
    response['Content-Range'] = f'bytes {start}-{end}/{file_size}'
    response['Accept-Ranges'] = 'bytes'

    return response