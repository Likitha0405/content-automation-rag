export const platforms = { instagram: 'Instagram', facebook: 'Facebook', linkedin: 'LinkedIn', x: 'X' }

export const statuses = {
  draft: 'Draft', pending_approval: 'Pending approval', approved: 'Approved',
  rejected: 'Rejected', archived: 'Archived',
}

export const label = (value) => (value.charAt(0).toUpperCase() + value.slice(1)).replaceAll('_', ' ')

export const fullText = (content, callToAction, hashtags) =>
  [content, callToAction, hashtags].map((part) => part.trim()).filter(Boolean).join('\n\n')

// X counts links as 23 and many symbols as 2
export function postLength(platform, text) {
  if (platform !== 'x') return [...text].length
  return [...text.replace(/https?:\/\/\S+/g, 'x'.repeat(23))].reduce((total, char) => {
    const c = char.codePointAt(0)
    const light = c <= 4351 || (c >= 8192 && c <= 8205) || (c >= 8208 && c <= 8223) || (c >= 8242 && c <= 8247)
    return total + (light ? 1 : 2)
  }, 0)
}