import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'

export default function useServices() {
  const [services, setServices] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const refresh = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      setServices(await api('/services'))
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void refresh()
  }, [refresh])

  const createService = async (data) => {
    await api('/services', { method: 'POST', body: data })
    await refresh()
  }
  const updateService = async (id, data) => {
    await api(`/services/${id}`, { method: 'PUT', body: data })
    await refresh()
  }
  const deactivateService = async (id) => {
    await api(`/services/${id}`, { method: 'DELETE' })
    await refresh()
  }

  return { services, loading, error, refresh, createService, updateService, deactivateService }
}
