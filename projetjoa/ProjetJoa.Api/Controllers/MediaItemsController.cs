using Microsoft.AspNetCore.Mvc;
using ProjetJoa.Api.Models;
using Microsoft.AspNetCore.Authorization;

namespace ProjetJoa.Api.Controllers;

[Authorize]
[ApiController]
[Route("api/[controller]")]
public class MediaItemsController : ControllerBase
{
    private static readonly List<MediaItem> Items = new()
    {
        new MediaItem { Id = 1, Title = "Film 1", Type = "video", Description = "Premier film" },
        new MediaItem { Id = 2, Title = "Ebook 1", Type = "ebook", Description = "Premier ebook" }
    };

    [HttpGet]
    public ActionResult<IEnumerable<MediaItem>> GetAll() => Items;

    [HttpGet("{id:int}")]
    public ActionResult<MediaItem> GetById(int id)
    {
        var item = Items.FirstOrDefault(m => m.Id == id);
        return item is null ? NotFound() : Ok(item);
    }
}