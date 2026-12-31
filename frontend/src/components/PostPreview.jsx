import { platforms } from '../utils/posts'

export default function PostPreview({ platform, title, content, callToAction, hashtags }) {
  return (
    <div className={`border border-line bg-white p-4 ${platform === 'x' ? 'max-w-sm' : 'max-w-md'}`}>
      <p className="mb-3 font-semibold">Your business <span className="font-normal text-olive-dark">on {platforms[platform]}</span></p>
      {platform === 'instagram' && (
        <div className="mb-3 grid aspect-square place-items-center bg-parchment text-olive-dark">Image not included</div>
      )}
      {(platform === 'linkedin' || platform === 'facebook') && title && <p className="mb-2 font-serif text-xl">{title}</p>}
      <p className="whitespace-pre-wrap break-words">{content}</p>
      {callToAction && <p className="mt-3 whitespace-pre-wrap font-semibold">{callToAction}</p>}
      {hashtags && <p className="mt-3 break-words text-orange-dark">{hashtags}</p>}
      <p className="mt-4 border-t border-line pt-2 text-olive-dark">Preview only. The live post may look different.</p>
    </div>
  )
}