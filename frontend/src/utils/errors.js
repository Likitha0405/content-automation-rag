export function errorMessage(error) {
  const data = error.response?.data
  if (data?.details?.length) {
    return data.details.map((d) => `${d.field.replace('body.', '')}: ${d.error}`).join('. ')
  }
  return data?.message ?? 'Cannot reach the server. Check that the backend is running.'
}