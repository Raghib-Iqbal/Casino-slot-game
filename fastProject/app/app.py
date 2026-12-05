
from fastapi import FastAPI,HTTPException,File,UploadFile,Form,Depends
from app.schemas import PostCreate,UserUpdate,UserCreate,UserRead
from app.db import Post,create_db_and_tables,get_async_session
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from sqlalchemy import select
from app.images import imagekit
#from imagekitio.models.UploadFileRequestOptions import UploadFileRequestOptions
import shutil
import os
import uuid
import tempfile
from app.users import auth_backend,current_active_user,fastapi_users

@asynccontextmanager
async def lifespan(app:FastAPI):
    await create_db_and_tables()
    yield




app=FastAPI(lifespan=lifespan)

app.include_router(fastapi_users.get_auth_router(auth_backend), prefix='/auth/jwt', tags=["auth"])
app.include_router(fastapi_users.get_register_router(UserRead, UserCreate), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_reset_password_router(), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_verify_router(UserRead), prefix="/auth", tags=["auth"])
app.include_router(fastapi_users.get_users_router(UserRead, UserUpdate), prefix="/users", tags=["users"])







@app.post("/upload")
async def uploadFile(
    file: UploadFile = File(...),
    caption: str = Form(""),
    session: AsyncSession = Depends(get_async_session)
):
    try:
        # Read the uploaded file
        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Empty file"
            )

        # Upload to ImageKit
        upload_result = imagekit.files.upload(
            file=file_content,
            file_name=file.filename,
        )

        # Save information in database
        post = Post(
            caption=caption,
            url=upload_result.url,
            file_type=(
                "video"
                if file.content_type and file.content_type.startswith("video/")
                else "image"
            ),
            file_name=upload_result.name
        )

        session.add(post)
        await session.commit()
        await session.refresh(post)

        return post

    except HTTPException:
        raise

    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()




# @app.post("/upload")
# async def uploadFile(
#         file:UploadFile=File(...),
#         caption:str=Form(""),
#         session:AsyncSession=Depends(get_async_session)
# ):
#     temp_file_path=None

#     try:
#         with tempfile.NamedTemporaryFile(delete=False,suffix=os.path.splitext(file.filename)[1]) as temp_file:
#             temp_file_path=temp_file.name
#             shutil.copyfileobj(file.file,temp_file)
#         upload_result=imagekit.upload_kit(
#             file=open(temp_file_path,"rb"),
#             file_name=file.filename,
#             options=UploadFileRequestOptions(
#                 use_unique_file_name=True,
#                 tags=["backend-update"]
#             )
#         )
#         if upload_result.response.http_status_code==200:

#             post=Post(
#                 caption=caption,
#                 url=upload_result.url,
#                 file_type="video" if file.content_type.startswith("video/") else "image",
#                 file_name=upload_result.name
#             )
#             session.add(post)
#             await session.commit()
#             await session.refresh(post)
#             return post
#     except Exception as e:
#         pass
#     finally:
#         if temp_file_path and os.path.exists(temp_file_path):
#             os.unlink(temp_file_path)

#         file.file.close()

    

@app.get("/feed")
async  def getFeed(
        session:AsyncSession=Depends(get_async_session)
):
    result=await session.execute(select(Post).order_by(Post.created_at.desc()))
    posts=[row[0] for row in result.all()]
    postData=[]
    for post in posts:
        postData.append(
            {
                "id":str(post.id),
                "caption":post.caption,
                "url":post.url,
                "file_type":post.file_type,
                "file_name":post.file_name,
                "created_at":post.created_at.isoformat()
            }
        )

    return {"posts": postData}















# textPost = {
#     1: {"title": "New Post", "content": "Cool test post"},
#     2: {"title": "Python Learning", "content": "Started learning Python today. Excited to explore new possibilities!"},
#     3: {"title": "Web Development", "content": "Building websites with HTML, CSS, and JavaScript is fun."},
#     4: {"title": "Coding Journey", "content": "Every bug I fix makes me a better programmer."},
#     5: {"title": "Tech News", "content": "Technology is evolving faster than ever. Keep learning!"},
#     6: {"title": "Project Update", "content": "Working on a new project. Hope to finish it soon!"},
#     7: {"title": "Good Morning", "content": "A fresh day brings new opportunities to learn something new."},
#     8: {"title": "Problem Solving", "content": "Practicing competitive programming to improve my problem-solving skills."},
#     9: {"title": "Stay Consistent", "content": "Consistency is more important than motivation. Keep moving forward!"},
#     10: {"title": "Hello World", "content": "My first step towards building something amazing. Hello, world!"}
# }


# @app.get("/posts")
# def getAllPosts(limit:int=None):
#     if limit:
#         return list(textPost.values())[:limit]
#     return textPost


# @app.get("/posts/{id}")
# def getPost(id:int)->PostCreate:
#     if id not in textPost:
#         raise HTTPException(status_code=404,detail="Post not found")

#     return textPost.get(id)



# @app.post("/posts") # what ever this function is going to return is this -> type
# def createPost(post:PostCreate) -> PostCreate:
#     newPost={"title":post.title,"content":post.content}
#     textPost[max(textPost.keys())-1]=newPost
#     return newPost



# @app.delete("/posts")
# def deletePost(id:int):
#     if id not in textPost:
#         raise HTTPException(status_code=404,detail="Post not found")
#     deletedPost = textPost.pop(1, None)
#     return deletedPost


