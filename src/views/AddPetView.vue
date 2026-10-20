
<script setup>
import { onMounted, ref } from 'vue';
import { RouterLink, useRouter } from 'vue-router';

const API_URL = 'http://localhost:3000';
const router = useRouter();

const tutores = ref([]);
const carregandoTutores = ref(false);
const salvando = ref(false);
const erro = ref('');

const novoPet = ref({
  nome: '',
  especie: '',
  tutorId: '',
});

async function carregarTutores() {
  carregandoTutores.value = true;

  try {
    const resposta = await fetch(`${API_URL}/tutores`);

    if (!resposta.ok) {
      throw new Error('Não foi possível carregar os tutores.');
    }

    tutores.value = await resposta.json();
  } catch (e) {
    erro.value = e.message;
  } finally {
    carregandoTutores.value = false;
  }
}

async function salvarPet() {
  erro.value = '';

  if (
    !novoPet.value.nome.trim() ||
    !novoPet.value.especie ||
    !novoPet.value.tutorId
  ) {
    erro.value = 'Preencha todos os campos obrigatórios.';
    return;
  }

  salvando.value = true;

  try {
    const resposta = await fetch(`${API_URL}/pets`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        nome: novoPet.value.nome.trim(),
        especie: novoPet.value.especie,
        tutorId: String(novoPet.value.tutorId),
      }),
    });

    if (!resposta.ok) {
      throw new Error('Não foi possível cadastrar o pet.');
    }

    await router.push('/pets');
  } catch (e) {
    erro.value = e.message;
  } finally {
    salvando.value = false;
  }
}

onMounted(carregarTutores);
</script>

<template>
  <div>
    <header class="mb-4">
      <h1 class="h2 fw-bold">Cadastrar Pet</h1>
      <p class="text-secondary">
        Preencha os dados do pet e selecione seu tutor.
      </p>
    </header>

    <RouterLink
      to="/pets"
      class="btn btn-outline-primary mb-4"
    >
      Lista de Pets
    </RouterLink>

    <div v-if="erro" class="alert alert-danger">
      {{ erro }}
    </div>

    <div
      v-if="!carregandoTutores && tutores.length === 0"
      class="alert alert-warning"
    >
      Cadastre um tutor antes de cadastrar um pet.
      <RouterLink to="/tutores/novo">
        Cadastrar tutor
      </RouterLink>
    </div>

    <form class="row g-3" @submit.prevent="salvarPet">
      <div class="col-md-6">
        <label for="nome" class="form-label">
          Nome do pet 
        </label>
        <input
          id="nome"
          v-model.trim="novoPet.nome"
          type="text"
          class="form-control"
          placeholder="Ex.: Luna"
          required
        />
      </div>

      <div class="col-md-6">
        <label for="especie" class="form-label">
          Espécie *
        </label>
        <select
          id="especie"
          v-model="novoPet.especie"
          class="form-select"
          required
        >
          <option value="" disabled>
            Selecione a espécie
          </option>
          <option value="Cachorro">Cachorro</option>
          <option value="Gato">Gato</option>
          <option value="Coelho">Coelho</option>
          <option value="Tartaruga">Tartaruga</option>
          <option value="Ave">Ave</option>
          <option value="Outro">Outro</option>
        </select>
      </div>

      <div class="col-md-6">
        <label for="tutorId" class="form-label">
          Tutor responsável
        </label>
        <select
          id="tutorId"
          v-model="novoPet.tutorId"
          class="form-select"
          required
          :disabled="carregandoTutores || tutores.length === 0"
        >
          <option value="" disabled>
            Selecione o tutor
          </option>
          <option
            v-for="tutor in tutores"
            :key="tutor.id"
            :value="String(tutor.id)"
          >
            {{ tutor.nome }}
          </option>
        </select>
      </div>

      <div class="col-12 d-flex gap-2">
        <button
          type="submit"
          class="btn btn-success"
          :disabled="
            !novoPet.nome.trim() ||
            !novoPet.especie ||
            !novoPet.tutorId ||
            salvando
          "
        >
          {{ salvando ? 'Salvando...' : 'Salvar Pet' }}
        </button>

        <RouterLink to="/pets" class="btn btn-secondary">
          Cancelar
        </RouterLink>
      </div>
    </form>
  </div>
</template>
