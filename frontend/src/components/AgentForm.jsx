import { useState } from 'react'
import { Stack, Typography, TextField, Button } from '@mui/material'
import API from '../api/client'

export default function AgentForm({ onAgentCreated }) {
  const [form, setForm] = useState({
    name: '',
    role: '',
    system_prompt: ''
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSubmit = async () => {
    try {
      await API.post('/agents', form)
      alert('Agent created successfully')

      setForm({
        name: '',
        role: '',
        system_prompt: ''
      })

      if (typeof onAgentCreated === 'function') {
        onAgentCreated()
      }
    } catch (error) {
      console.error(error)
      alert('Failed to create agent')
    }
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h6">
        Create Agent
      </Typography>

      <TextField
        label="Agent Name"
        name="name"
        value={form.name}
        onChange={handleChange}
        fullWidth
      />

      <TextField
        label="Role"
        name="role"
        value={form.role}
        onChange={handleChange}
        fullWidth
      />

      <TextField
        label="System Prompt"
        name="system_prompt"
        value={form.system_prompt}
        onChange={handleChange}
        multiline
        rows={4}
        fullWidth
      />

      <Button
        variant="contained"
        onClick={handleSubmit}
      >
        Create Agent
      </Button>
    </Stack>
  )
}