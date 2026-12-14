import React from 'react'
import { ExternalLink } from 'lucide-react'
import { SlackService } from '../../services/api'

export const InstallButton = () => {
  const handleInstall = async () => {
    try {
      const redirect = encodeURIComponent(window.location.origin)
      const res = await SlackService.getInstallUrl(redirect)
      const url = res?.install_url || res?.data?.install_url
      if (url) {
        window.location.href = url
      }
    } catch {}
  }

  return (
    <button className="slack-install-btn" onClick={handleInstall}>
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none">
        <path d="M6 15a2 2 0 1 1-4 0 2 2 0 0 1 4 0z" fill="#E01E5A"/>
        <path d="M8 15a2 2 0 1 1 4 0 2 2 0 0 1-4 0z" fill="#E01E5A"/>
        <path d="M10 6a2 2 0 1 1 0-4 2 2 0 0 1 0 4z" fill="#36C5F0"/>
        <path d="M10 8a2 2 0 1 1 0 4 2 2 0 0 1-0-4z" fill="#36C5F0"/>
        <path d="M18 10a2 2 0 1 1 4 0 2 2 0 0 1-4 0z" fill="#2EB67D"/>
        <path d="M16 10a2 2 0 1 1-4 0 2 2 0 0 1 4 0z" fill="#2EB67D"/>
        <path d="M14 18a2 2 0 1 1 0 4 2 2 0 0 1 0-4z" fill="#ECB22E"/>
        <path d="M14 16a2 2 0 1 1 0-4 2 2 0 0 1 0 4z" fill="#ECB22E"/>
      </svg>
      <span>Add to Slack</span>
      <ExternalLink size={15} className="slack-install-arrow" />
    </button>
  )
}