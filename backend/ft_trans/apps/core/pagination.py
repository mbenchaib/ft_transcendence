from rest_framework import pagination


# `?page=2`, 25 per page by default; the client may ask for up to 100 with `?page_size=`
class PageNumberPagination(pagination.PageNumberPagination):
    page_size_query_param = 'page_size'
    max_page_size = 100
