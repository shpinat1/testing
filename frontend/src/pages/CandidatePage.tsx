import { Container, Title, Text, Button, Paper, Stack, TextInput, Textarea, NumberInput, Select, MultiSelect, Group } from '@mantine/core'
import { useForm } from '@mantine/form'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '@/lib/api'
import { notifications } from '@mantine/notifications'

interface CandidateFormData {
  full_name: string
  city?: string
  work_format?: string
  experience_years?: number
  education_levels?: string[]
  languages?: Record<string, string>
  salary_desired?: number
  currency?: string
  skills?: string[]
  resume_text?: string
}

export function CandidatePage() {
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const form = useForm<CandidateFormData>({
    initialValues: {
      full_name: '',
      city: '',
      work_format: '',
      experience_years: 0,
      education_levels: [],
      languages: {},
      salary_desired: 0,
      currency: 'USD',
      skills: [],
      resume_text: ''
    },
    validate: {
      full_name: (value) => (value.length < 2 ? 'Name must be at least 2 characters' : null),
    },
  })

  const handleSubmit = async (values: CandidateFormData) => {
    setLoading(true)
    
    try {
      const response = await api.post('/candidates', values)
      const candidateId = response.data.id
      
      notifications.show({
        title: 'Success',
        message: 'Profile created successfully!',
        color: 'green'
      })
      
      // Navigate to chat or show success message
      navigate('/')
    } catch (error: any) {
      notifications.show({
        title: 'Error',
        message: error.response?.data?.detail || 'Failed to create profile',
        color: 'red'
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <Container size="md" py="xl">
      <Paper withBorder shadow="sm" p="xl" radius="md">
        <Title order={2} mb="md">
          Create Your Profile
        </Title>
        
        <form onSubmit={form.onSubmit(handleSubmit)}>
          <Stack spacing="md">
            <TextInput
              label="Full Name"
              placeholder="Enter your full name"
              required
              {...form.getInputProps('full_name')}
            />
            
            <TextInput
              label="City"
              placeholder="Enter your city"
              {...form.getInputProps('city')}
            />
            
            <Select
              label="Work Format Preference"
              placeholder="Select work format"
              data={[
                { value: 'remote', label: 'Remote' },
                { value: 'hybrid', label: 'Hybrid' },
                { value: 'onsite', label: 'On-site' },
              ]}
              {...form.getInputProps('work_format')}
            />
            
            <NumberInput
              label="Years of Experience"
              placeholder="Enter years of experience"
              min={0}
              max={50}
              {...form.getInputProps('experience_years')}
            />
            
            <MultiSelect
              label="Skills"
              placeholder="Select your skills"
              data={[
                'JavaScript', 'Python', 'Java', 'React', 'Node.js', 'SQL',
                'AWS', 'Docker', 'Kubernetes', 'Machine Learning', 'Data Science'
              ]}
              searchable
              creatable
              {...form.getInputProps('skills')}
            />
            
            <NumberInput
              label="Desired Salary"
              placeholder="Enter desired salary"
              min={0}
              {...form.getInputProps('salary_desired')}
            />
            
            <Select
              label="Currency"
              placeholder="Select currency"
              data={[
                { value: 'USD', label: 'USD' },
                { value: 'EUR', label: 'EUR' },
                { value: 'KZT', label: 'KZT' },
              ]}
              {...form.getInputProps('currency')}
            />
            
            <Textarea
              label="Resume Text (Optional)"
              placeholder="Paste your resume text here for AI parsing..."
              minRows={4}
              {...form.getInputProps('resume_text')}
            />
            
            <Group position="right" mt="md">
              <Button type="submit" loading={loading}>
                Create Profile
              </Button>
            </Group>
          </Stack>
        </form>
      </Paper>
    </Container>
  )
}
