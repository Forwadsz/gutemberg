namespace ProjetJoa.Api.Models
{
    public class MediaItem
    {
        public int Id { get; set; }
        public string Title { get; set; } = string.Empty;
        public string Type { get; set; } = string.Empty; // "video" ou "ebook"
        public string Description { get; set; } = string.Empty;
    }
}